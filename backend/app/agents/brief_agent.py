"""SEO Content Brief Agent — generates structured content briefs using Claude API."""

import json
import logging
import uuid
from datetime import datetime, timezone
from typing import Optional

import anthropic
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models.keyword import Keyword
from app.models.brief import Brief

logger = logging.getLogger(__name__)
settings = get_settings()

BRIEF_GENERATION_SYSTEM_PROMPT = """You are a senior SEO content strategist. Generate a comprehensive, actionable SEO content brief as a JSON object with the following structure:

{
  "title": "A compelling, SEO-optimized title for the content piece",
  "meta_description": "A 150-160 character meta description that includes the target keyword naturally",
  "target_keyword": "The primary keyword to target",
  "secondary_keywords": ["list", "of", "secondary", "LSI", "keywords"],
  "suggested_h1": "The recommended H1 heading for the page",
  "content_outline": [
    {
      "section": "Section heading (H2)",
      "talking_points": ["Key point 1", "Key point 2", "Key point 3"]
    }
  ],
  "word_count_target": 1800,
  "cta": "A specific call-to-action recommendation",
  "internal_linking_suggestions": ["Topic or page to link to"],
  "tone": "The recommended tone of voice (e.g., authoritative, conversational, technical)",
  "competitor_angles_to_beat": ["Angle or approach to outperform competitors"]
}

Make the brief comprehensive and actionable. Include at least 5 content outline sections, 5 secondary keywords, and 3 competitor angles.
Return ONLY valid JSON — no markdown fences, no explanatory text."""


class BriefAgent:
    """Agent that generates SEO content briefs using Claude API."""

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    async def generate(
        self,
        keyword_id: str,
        target_audience: str = "general",
        db: Optional[AsyncSession] = None,
    ) -> dict:
        """
        Generate a full SEO content brief for a keyword.

        Args:
            keyword_id: UUID of the keyword to generate a brief for.
            target_audience: Target audience description.
            db: Async database session.

        Returns:
            Dictionary containing the generated brief data.
        """
        if not db:
            raise ValueError("Database session is required for brief generation")

        # Fetch the keyword from database
        result = await db.execute(
            select(Keyword).where(Keyword.id == str(keyword_id))
        )
        keyword = result.scalar_one_or_none()

        if not keyword:
            raise ValueError(f"Keyword with ID {keyword_id} not found")

        logger.info(
            f"Generating brief for keyword: '{keyword.keyword}' "
            f"(intent: {keyword.search_intent}, audience: {target_audience})"
        )

        # Generate brief with Claude
        brief_data = await self._generate_with_claude(
            keyword=keyword.keyword,
            search_intent=keyword.search_intent or "informational",
            target_audience=target_audience,
            serp_context=keyword.serp_results,
        )

        # Store brief in database
        stored_brief = await self._store_brief(
            db=db,
            keyword=keyword,
            brief_data=brief_data,
            target_audience=target_audience,
        )

        return stored_brief

    async def _generate_with_claude(
        self,
        keyword: str,
        search_intent: str,
        target_audience: str,
        serp_context: Optional[str] = None,
    ) -> dict:
        """
        Call Claude API to generate an SEO content brief.

        Args:
            keyword: Target keyword.
            search_intent: informational/transactional/navigational.
            target_audience: Who the content is for.
            serp_context: JSON string of current SERP results for competitive context.

        Returns:
            Parsed brief data dictionary.
        """
        try:
            serp_info = ""
            if serp_context:
                try:
                    serp_results = json.loads(serp_context)
                    if serp_results:
                        serp_info = "\n\nCurrent top SERP results for competitive analysis:\n"
                        for r in serp_results[:5]:
                            serp_info += f"- {r.get('title', '')} ({r.get('domain', '')}): {r.get('snippet', '')}\n"
                except json.JSONDecodeError:
                    pass

            user_message = f"""Generate a comprehensive SEO content brief for the following:

Target Keyword: {keyword}
Search Intent: {search_intent}
Target Audience: {target_audience}
{serp_info}

Create a brief that would help a content writer produce a piece that ranks on the first page of Google for this keyword. Consider the search intent and target audience carefully when structuring the outline and choosing the tone."""

            message = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=4096,
                system=BRIEF_GENERATION_SYSTEM_PROMPT,
                messages=[{"role": "user", "content": user_message}],
            )

            response_text = message.content[0].text.strip()

            # Handle potential markdown fencing
            if response_text.startswith("```"):
                lines = response_text.split("\n")
                response_text = "\n".join(lines[1:-1])

            brief_data = json.loads(response_text)
            return brief_data

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Claude brief response as JSON: {e}")
            return self._fallback_brief(keyword, search_intent, target_audience)
        except Exception as e:
            logger.error(f"Claude API error during brief generation: {e}")
            return self._fallback_brief(keyword, search_intent, target_audience)

    def _fallback_brief(self, keyword: str, search_intent: str, target_audience: str) -> dict:
        """Generate a basic fallback brief when Claude API is unavailable."""
        return {
            "title": f"Complete Guide to {keyword.title()}",
            "meta_description": f"Discover everything about {keyword}. Expert insights and actionable tips for {target_audience}.",
            "target_keyword": keyword,
            "secondary_keywords": [f"{keyword} guide", f"best {keyword}", f"{keyword} tips"],
            "suggested_h1": f"The Ultimate {keyword.title()} Guide for {target_audience.title()}",
            "content_outline": [
                {"section": f"What is {keyword.title()}?", "talking_points": ["Definition", "Key concepts", "Why it matters"]},
                {"section": "Benefits and Advantages", "talking_points": ["Core benefits", "Real-world examples", "Data and statistics"]},
                {"section": "How to Get Started", "talking_points": ["Step-by-step guide", "Tools needed", "Common mistakes"]},
                {"section": "Best Practices", "talking_points": ["Expert tips", "Optimization strategies", "Case studies"]},
                {"section": "Conclusion and Next Steps", "talking_points": ["Key takeaways", "Action items", "Additional resources"]},
            ],
            "word_count_target": 1800,
            "cta": f"Start implementing {keyword} strategies today",
            "internal_linking_suggestions": [f"{keyword} tools", f"{keyword} case studies"],
            "tone": "authoritative yet approachable",
            "competitor_angles_to_beat": [
                "More comprehensive coverage",
                "Better structured content",
                "More actionable takeaways",
            ],
        }

    async def _store_brief(
        self,
        db: AsyncSession,
        keyword: Keyword,
        brief_data: dict,
        target_audience: str,
    ) -> dict:
        """
        Store a generated brief in the database.

        Args:
            db: Async database session.
            keyword: Source keyword model.
            brief_data: Generated brief data from Claude.
            target_audience: Target audience string.

        Returns:
            Dictionary representation of the stored brief.
        """
        brief = Brief(
            id=str(uuid.uuid4()),
            keyword_id=keyword.id,
            title=brief_data.get("title", ""),
            meta_description=brief_data.get("meta_description", ""),
            target_keyword=brief_data.get("target_keyword", keyword.keyword),
            secondary_keywords=json.dumps(brief_data.get("secondary_keywords", [])),
            suggested_h1=brief_data.get("suggested_h1", ""),
            content_outline=json.dumps(brief_data.get("content_outline", [])),
            word_count_target=brief_data.get("word_count_target", 1800),
            cta=brief_data.get("cta", ""),
            internal_linking_suggestions=json.dumps(
                brief_data.get("internal_linking_suggestions", [])
            ),
            tone=brief_data.get("tone", ""),
            competitor_angles=json.dumps(
                brief_data.get("competitor_angles_to_beat", [])
            ),
            search_intent=keyword.search_intent,
            target_audience=target_audience,
            status="draft",
            full_brief_json=json.dumps(brief_data),
        )

        db.add(brief)
        await db.commit()
        await db.refresh(brief)

        logger.info(f"Stored brief '{brief.title}' (ID: {brief.id})")

        return {
            "id": str(brief.id),
            "title": brief.title,
            "target_keyword": brief.target_keyword,
            "search_intent": brief.search_intent,
            "status": brief.status,
            "word_count_target": brief.word_count_target,
            "brief": brief_data,
        }

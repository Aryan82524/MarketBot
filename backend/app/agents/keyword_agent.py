"""Keyword Research Agent — orchestrates PyTrends, SerpAPI, and Claude for keyword analysis."""

import json
import logging
import uuid
from datetime import datetime, timezone
from typing import Optional

import anthropic
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models.keyword import Keyword
from app.services.serp_service import SerpService
from app.services.trends_service import TrendsService

logger = logging.getLogger(__name__)
settings = get_settings()

KEYWORD_ANALYSIS_SYSTEM_PROMPT = """You are an SEO expert. Analyze these keywords and return a JSON array with objects containing:
- keyword (string): the keyword phrase
- search_intent (string): one of "informational", "transactional", or "navigational"
- difficulty_score (number): a difficulty rating from 1-10 where 1 is easiest to rank for and 10 is hardest
- recommended (boolean): true if this keyword is worth targeting based on intent, difficulty, and potential value
- reason (string): a brief explanation of why this keyword is or isn't recommended

Consider the SERP competition data provided when scoring difficulty.
Return ONLY valid JSON — no markdown fences, no explanatory text before or after the JSON array."""


class KeywordAgent:
    """Agent that researches keywords using PyTrends + SerpAPI and analyzes them with Claude."""

    def __init__(self):
        self.trends_service = TrendsService()
        self.serp_service = SerpService()
        self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    async def research(
        self,
        topic: str,
        limit: int = 20,
        db: Optional[AsyncSession] = None,
    ) -> list[dict]:
        """
        Run full keyword research pipeline:
        1. Fetch rising queries from Google Trends
        2. Get SERP data for each keyword
        3. Analyze with Claude API
        4. Store results in database

        Args:
            topic: Topic to research keywords for.
            limit: Max number of keywords to process.
            db: Async database session for storing results.

        Returns:
            List of analyzed keyword dictionaries.
        """
        logger.info(f"Starting keyword research for topic: '{topic}' (limit: {limit})")

        # Step 1: Fetch trending keywords
        trending_keywords = self.trends_service.get_rising_queries(topic)
        logger.info(f"Found {len(trending_keywords)} trending queries for '{topic}'")

        if not trending_keywords:
            # Fallback: use the topic itself and common variations
            trending_keywords = [
                {"keyword": topic, "value": 100, "type": "top"},
                {"keyword": f"best {topic}", "value": 80, "type": "rising"},
                {"keyword": f"{topic} guide", "value": 70, "type": "rising"},
                {"keyword": f"{topic} tips", "value": 60, "type": "rising"},
                {"keyword": f"how to {topic}", "value": 50, "type": "rising"},
            ]

        # Limit keywords to process
        keywords_to_process = trending_keywords[:limit]
        keyword_strings = [kw["keyword"] for kw in keywords_to_process]

        # Step 2: Fetch SERP data for each keyword
        serp_data = {}
        for kw in keyword_strings:
            serp_results = self.serp_service.search(kw, num_results=10)
            serp_data[kw] = serp_results

        logger.info(f"Fetched SERP data for {len(serp_data)} keywords")

        # Step 3: Analyze with Claude
        analyzed_keywords = await self._analyze_with_claude(keyword_strings, serp_data)
        logger.info(f"Claude analyzed {len(analyzed_keywords)} keywords")

        # Step 4: Store in database
        if db:
            stored_keywords = await self._store_keywords(
                db, topic, analyzed_keywords, serp_data, keywords_to_process
            )
            logger.info(f"Stored {len(stored_keywords)} keywords in database")
            return stored_keywords

        return analyzed_keywords

    async def _analyze_with_claude(
        self, keywords: list[str], serp_data: dict[str, list[dict]]
    ) -> list[dict]:
        """
        Send keywords and SERP data to Claude for SEO analysis.

        Args:
            keywords: List of keyword strings.
            serp_data: Dictionary mapping keywords to their SERP results.

        Returns:
            List of analyzed keyword dictionaries.
        """
        try:
            # Build context for Claude
            keyword_context = []
            for kw in keywords:
                serp_results = serp_data.get(kw, [])
                serp_summary = []
                for result in serp_results[:5]:  # Top 5 for context
                    serp_summary.append(
                        f"- {result.get('title', '')} ({result.get('domain', '')})"
                    )

                keyword_context.append({
                    "keyword": kw,
                    "top_serp_results": serp_summary,
                    "num_serp_results": len(serp_results),
                })

            user_message = f"""Analyze the following keywords for the SEO campaign.

Keywords and their current SERP competition:

{json.dumps(keyword_context, indent=2)}

Return your analysis as a JSON array."""

            message = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=4096,
                system=KEYWORD_ANALYSIS_SYSTEM_PROMPT,
                messages=[{"role": "user", "content": user_message}],
            )

            response_text = message.content[0].text.strip()

            # Parse JSON response — handle potential markdown fencing
            if response_text.startswith("```"):
                lines = response_text.split("\n")
                response_text = "\n".join(lines[1:-1])

            analyzed = json.loads(response_text)
            return analyzed

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Claude response as JSON: {e}")
            # Return basic analysis as fallback
            return [
                {
                    "keyword": kw,
                    "search_intent": "informational",
                    "difficulty_score": 5,
                    "recommended": True,
                    "reason": "Unable to analyze with AI — defaulted to moderate difficulty",
                }
                for kw in keywords
            ]
        except Exception as e:
            logger.error(f"Claude API error during keyword analysis: {e}")
            return [
                {
                    "keyword": kw,
                    "search_intent": "informational",
                    "difficulty_score": 5,
                    "recommended": True,
                    "reason": f"AI analysis unavailable: {str(e)}",
                }
                for kw in keywords
            ]

    async def _store_keywords(
        self,
        db: AsyncSession,
        topic: str,
        analyzed_keywords: list[dict],
        serp_data: dict[str, list[dict]],
        trend_data: list[dict],
    ) -> list[dict]:
        """
        Store analyzed keywords in the database.

        Args:
            db: Async database session.
            topic: Research topic.
            analyzed_keywords: Claude's analysis results.
            serp_data: Raw SERP results.
            trend_data: Raw trend data.

        Returns:
            List of stored keyword data dictionaries.
        """
        stored = []
        trend_lookup = {td["keyword"]: td for td in trend_data}

        for analysis in analyzed_keywords:
            kw_text = analysis.get("keyword", "")
            keyword = Keyword(
                id=str(uuid.uuid4()),
                keyword=kw_text,
                topic=topic,
                search_intent=analysis.get("search_intent"),
                difficulty_score=analysis.get("difficulty_score"),
                recommended=analysis.get("recommended", False),
                reason=analysis.get("reason"),
                search_volume=trend_lookup.get(kw_text, {}).get("value"),
                trend_data=json.dumps(trend_lookup.get(kw_text, {})),
                serp_results=json.dumps(serp_data.get(kw_text, [])),
            )

            db.add(keyword)
            stored.append({
                "id": str(keyword.id),
                "keyword": keyword.keyword,
                "topic": keyword.topic,
                "search_intent": keyword.search_intent,
                "difficulty_score": keyword.difficulty_score,
                "recommended": keyword.recommended,
                "reason": keyword.reason,
            })

        await db.commit()
        return stored

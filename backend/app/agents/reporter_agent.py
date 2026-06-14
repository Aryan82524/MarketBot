"""Campaign Reporter Agent — builds weekly health reports with Claude analysis."""

import json
import logging
import uuid
from datetime import datetime, timezone, timedelta
from typing import Optional

import anthropic
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models.keyword import Keyword
from app.models.brief import Brief
from app.models.report import Report
from app.services.slack_service import SlackService
from app.services.email_service import EmailService

logger = logging.getLogger(__name__)
settings = get_settings()

REPORT_SUMMARY_SYSTEM_PROMPT = """You are a digital marketing analyst. Write a concise, insightful 200-word campaign summary based on the provided metrics.

Focus on:
- Key achievements and wins
- Actionable insights from the data
- Recommendations for the coming week
- Any concerning trends to address

Write in a professional but engaging tone. Use specific numbers from the data provided.
Return ONLY the summary text — no headers, no bullet points, no formatting. Just a clean paragraph."""


class ReporterAgent:
    """Agent that generates weekly campaign health reports."""

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.slack_service = SlackService()
        self.email_service = EmailService()

    async def generate_report(
        self,
        db: AsyncSession,
        send_slack: bool = True,
        send_email: bool = False,
        email_to: Optional[str] = None,
    ) -> dict:
        """
        Generate a full weekly campaign health report.

        Args:
            db: Async database session.
            send_slack: Whether to send report to Slack.
            send_email: Whether to send report via email.
            email_to: Recipient email address.

        Returns:
            Dictionary containing the full report data.
        """
        logger.info("Generating weekly campaign report...")

        # Calculate date range (last 7 days)
        now = datetime.now(timezone.utc)
        period_start = now - timedelta(days=7)
        period_end = now

        # Pull metrics from database
        metrics = await self._calculate_metrics(db, period_start, period_end)

        # Generate campaign summary with Claude
        campaign_summary = await self._generate_summary(metrics)

        # Build full report
        report_data = {
            "title": f"Weekly Campaign Report — {period_start.strftime('%b %d')} to {period_end.strftime('%b %d, %Y')}",
            "period": f"{period_start.strftime('%b %d')} — {period_end.strftime('%b %d, %Y')}",
            "period_start": period_start.isoformat(),
            "period_end": period_end.isoformat(),
            "total_keywords": metrics["total_keywords"],
            "total_briefs": metrics["total_briefs"],
            "avg_difficulty_score": metrics["avg_difficulty_score"],
            "briefs_by_intent": metrics["briefs_by_intent"],
            "top_keywords": metrics["top_keywords"],
            "campaign_summary": campaign_summary,
        }

        # Build HTML email
        html_report = self.email_service.build_report_html(report_data)

        # Store report in database
        report = Report(
            id=str(uuid.uuid4()),
            title=report_data["title"],
            period_start=period_start,
            period_end=period_end,
            total_briefs=metrics["total_briefs"],
            total_keywords=metrics["total_keywords"],
            avg_difficulty_score=metrics["avg_difficulty_score"],
            briefs_by_intent=json.dumps(metrics["briefs_by_intent"]),
            top_keywords=json.dumps(metrics["top_keywords"]),
            campaign_summary=campaign_summary,
            report_json=json.dumps(report_data),
            report_html=html_report,
        )

        db.add(report)

        # Send notifications
        if send_slack:
            slack_sent = await self.slack_service.send_report(report_data)
            report.slack_sent = slack_sent

        if send_email and email_to:
            email_sent = await self.email_service.send_report_email(
                to_email=email_to,
                subject=report_data["title"],
                html_content=html_report,
            )
            report.email_sent = email_sent

        await db.commit()
        await db.refresh(report)

        logger.info(f"Report generated and stored (ID: {report.id})")

        return {
            "id": str(report.id),
            "title": report.title,
            "period_start": period_start.isoformat(),
            "period_end": period_end.isoformat(),
            "total_keywords": metrics["total_keywords"],
            "total_briefs": metrics["total_briefs"],
            "avg_difficulty_score": metrics["avg_difficulty_score"],
            "campaign_summary": campaign_summary,
            "slack_sent": report.slack_sent,
            "email_sent": report.email_sent,
        }

    async def _calculate_metrics(
        self, db: AsyncSession, period_start: datetime, period_end: datetime
    ) -> dict:
        """
        Calculate campaign metrics for the given period.

        Args:
            db: Async database session.
            period_start: Start of the reporting period.
            period_end: End of the reporting period.

        Returns:
            Dictionary of calculated metrics.
        """
        # Total keywords in period
        kw_count_result = await db.execute(
            select(func.count(Keyword.id)).where(
                Keyword.created_at >= period_start,
                Keyword.created_at <= period_end,
            )
        )
        total_keywords = kw_count_result.scalar() or 0

        # Total briefs in period
        brief_count_result = await db.execute(
            select(func.count(Brief.id)).where(
                Brief.created_at >= period_start,
                Brief.created_at <= period_end,
            )
        )
        total_briefs = brief_count_result.scalar() or 0

        # Average difficulty score
        avg_diff_result = await db.execute(
            select(func.avg(Keyword.difficulty_score)).where(
                Keyword.created_at >= period_start,
                Keyword.created_at <= period_end,
                Keyword.difficulty_score.isnot(None),
            )
        )
        avg_difficulty = avg_diff_result.scalar() or 0.0

        # Briefs by intent
        intent_result = await db.execute(
            select(Brief.search_intent, func.count(Brief.id))
            .where(
                Brief.created_at >= period_start,
                Brief.created_at <= period_end,
            )
            .group_by(Brief.search_intent)
        )
        briefs_by_intent = {
            intent or "unknown": count for intent, count in intent_result.all()
        }

        # Top keywords (recommended, ordered by difficulty)
        top_kw_result = await db.execute(
            select(Keyword.keyword)
            .where(
                Keyword.created_at >= period_start,
                Keyword.created_at <= period_end,
                Keyword.recommended == True,
            )
            .order_by(Keyword.difficulty_score.asc())
            .limit(10)
        )
        top_keywords = [row[0] for row in top_kw_result.all()]

        return {
            "total_keywords": total_keywords,
            "total_briefs": total_briefs,
            "avg_difficulty_score": round(float(avg_difficulty), 1),
            "briefs_by_intent": briefs_by_intent,
            "top_keywords": top_keywords,
        }

    async def _generate_summary(self, metrics: dict) -> str:
        """
        Use Claude to write a natural language campaign summary.

        Args:
            metrics: Calculated campaign metrics.

        Returns:
            200-word campaign summary string.
        """
        try:
            user_message = f"""Write a 200-word campaign summary based on these weekly metrics:

- Total Keywords Analyzed: {metrics['total_keywords']}
- Total Briefs Generated: {metrics['total_briefs']}
- Average Keyword Difficulty Score: {metrics['avg_difficulty_score']}/10
- Briefs by Search Intent: {json.dumps(metrics['briefs_by_intent'])}
- Top Recommended Keywords: {', '.join(metrics['top_keywords'][:5]) if metrics['top_keywords'] else 'None this week'}

Provide actionable insights and recommendations."""

            message = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1024,
                system=REPORT_SUMMARY_SYSTEM_PROMPT,
                messages=[{"role": "user", "content": user_message}],
            )

            summary = message.content[0].text.strip()
            logger.info("Claude generated campaign summary successfully")
            return summary

        except Exception as e:
            logger.error(f"Claude API error during summary generation: {e}")
            return (
                f"This week, MarketBot analyzed {metrics['total_keywords']} keywords and "
                f"generated {metrics['total_briefs']} SEO content briefs. The average keyword "
                f"difficulty score was {metrics['avg_difficulty_score']}/10. "
                f"{'Top recommended keywords include: ' + ', '.join(metrics['top_keywords'][:3]) + '.' if metrics['top_keywords'] else ''} "
                f"Continue optimizing content strategy based on these insights."
            )

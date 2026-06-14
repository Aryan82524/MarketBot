"""Celery background tasks with retry logic."""

import asyncio
import json
import logging
from celery import Celery
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

# Create Celery app
celery_app = Celery(
    "marketbot",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.REDIS_URL,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)

# Synchronous engine for Celery workers (Celery doesn't support async natively)
sync_engine = create_engine(settings.sync_database_url, pool_size=5, max_overflow=10)
SyncSession = sessionmaker(bind=sync_engine)


def run_async(coro):
    """Helper to run async code in a sync Celery task."""
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@celery_app.task(
    name="tasks.research_keywords",
    bind=True,
    max_retries=3,
    default_retry_delay=60,
    acks_late=True,
)
def research_keywords_task(self, topic: str, limit: int = 20):
    """
    Background task: Run keyword research for a topic.

    Args:
        topic: The topic to research.
        limit: Max number of keywords to analyze.

    Returns:
        Dictionary with task results.
    """
    try:
        logger.info(f"[Celery] Starting keyword research for '{topic}'")

        from app.agents.keyword_agent import KeywordAgent
        from app.database import AsyncSessionLocal

        agent = KeywordAgent()

        async def _run():
            async with AsyncSessionLocal() as db:
                result = await agent.research(topic=topic, limit=limit, db=db)
                return result

        results = run_async(_run())

        logger.info(f"[Celery] Keyword research complete: {len(results)} keywords")
        return {
            "status": "success",
            "topic": topic,
            "keywords_analyzed": len(results),
        }

    except Exception as exc:
        logger.error(f"[Celery] Keyword research failed: {str(exc)}")
        raise self.retry(exc=exc, countdown=60)


@celery_app.task(
    name="tasks.generate_brief",
    bind=True,
    max_retries=3,
    default_retry_delay=60,
    acks_late=True,
)
def generate_brief_task(self, keyword_id: str, target_audience: str = "general"):
    """
    Background task: Generate an SEO content brief for a keyword.

    Args:
        keyword_id: UUID of the keyword.
        target_audience: Target audience description.

    Returns:
        Dictionary with task results.
    """
    try:
        logger.info(f"[Celery] Generating brief for keyword ID: {keyword_id}")

        from app.agents.brief_agent import BriefAgent
        from app.database import AsyncSessionLocal

        agent = BriefAgent()

        async def _run():
            async with AsyncSessionLocal() as db:
                result = await agent.generate(
                    keyword_id=keyword_id,
                    target_audience=target_audience,
                    db=db,
                )
                return result

        result = run_async(_run())

        logger.info(f"[Celery] Brief generated: {result.get('title', 'Unknown')}")
        return {
            "status": "success",
            "brief_id": result.get("id"),
            "title": result.get("title"),
        }

    except Exception as exc:
        logger.error(f"[Celery] Brief generation failed: {str(exc)}")
        raise self.retry(exc=exc, countdown=60)


@celery_app.task(
    name="tasks.generate_report",
    bind=True,
    max_retries=3,
    default_retry_delay=60,
    acks_late=True,
)
def generate_report_task(self, send_slack: bool = True, send_email: bool = False, email_to: str = None):
    """
    Background task: Generate a weekly campaign report.

    Args:
        send_slack: Whether to send the report to Slack.
        send_email: Whether to send via email.
        email_to: Recipient email address.

    Returns:
        Dictionary with task results.
    """
    try:
        logger.info("[Celery] Generating campaign report...")

        from app.agents.reporter_agent import ReporterAgent
        from app.database import AsyncSessionLocal

        agent = ReporterAgent()

        async def _run():
            async with AsyncSessionLocal() as db:
                result = await agent.generate_report(
                    db=db,
                    send_slack=send_slack,
                    send_email=send_email,
                    email_to=email_to,
                )
                return result

        result = run_async(_run())

        logger.info(f"[Celery] Report generated: {result.get('title', 'Unknown')}")
        return {
            "status": "success",
            "report_id": result.get("id"),
            "title": result.get("title"),
            "slack_sent": result.get("slack_sent"),
            "email_sent": result.get("email_sent"),
        }

    except Exception as exc:
        logger.error(f"[Celery] Report generation failed: {str(exc)}")
        raise self.retry(exc=exc, countdown=60)


# Periodic beat schedule (if using Celery Beat)
celery_app.conf.beat_schedule = {
    "weekly-keyword-research": {
        "task": "tasks.research_keywords",
        "schedule": 604800.0,  # 7 days in seconds
        "args": ("digital marketing", 20),
    },
    "weekly-campaign-report": {
        "task": "tasks.generate_report",
        "schedule": 604800.0,  # 7 days in seconds
        "kwargs": {"send_slack": True},
    },
}

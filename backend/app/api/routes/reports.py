"""Report API routes."""

import json
import logging
from fastapi import APIRouter, Query, HTTPException
from sqlalchemy import select, func

from app.api.deps import DbSession, CurrentUser
from app.agents.reporter_agent import ReporterAgent
from app.models.report import Report
from app.schemas.report import (
    ReportGenerateResponse,
    ReportListResponse,
    ReportResponse,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/reports", tags=["Reports"])


@router.post("/generate", response_model=ReportGenerateResponse)
async def generate_report(
    db: DbSession,
    user: CurrentUser,
):
    """Manually trigger a campaign health report generation."""
    try:
        agent = ReporterAgent()
        result = await agent.generate_report(
            db=db,
            send_slack=True,
            send_email=False,
        )

        return ReportGenerateResponse(
            success=True,
            data=result,
            message="Campaign report generated successfully",
        )

    except Exception as e:
        logger.error(f"Report generation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Report generation failed: {str(e)}")


@router.get("/", response_model=ReportListResponse)
async def list_reports(
    db: DbSession,
    user: CurrentUser,
    limit: int = Query(20, ge=1, le=100, description="Max results"),
    offset: int = Query(0, ge=0, description="Result offset"),
):
    """List all generated campaign reports."""
    try:
        query = select(Report)

        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0

        # Apply pagination and ordering
        query = query.order_by(Report.created_at.desc()).limit(limit).offset(offset)
        result = await db.execute(query)
        reports = result.scalars().all()

        report_responses = []
        for report in reports:
            report_responses.append(
                ReportResponse(
                    id=report.id,
                    title=report.title,
                    period_start=report.period_start,
                    period_end=report.period_end,
                    total_briefs=report.total_briefs,
                    total_keywords=report.total_keywords,
                    avg_difficulty_score=report.avg_difficulty_score,
                    briefs_by_intent=json.loads(report.briefs_by_intent) if report.briefs_by_intent else None,
                    top_keywords=json.loads(report.top_keywords) if report.top_keywords else None,
                    campaign_summary=report.campaign_summary,
                    report_json=json.loads(report.report_json) if report.report_json else None,
                    slack_sent=report.slack_sent,
                    email_sent=report.email_sent,
                    created_at=report.created_at,
                )
            )

        return ReportListResponse(
            success=True,
            data=report_responses,
            total=total,
            message=f"Retrieved {len(reports)} reports",
        )

    except Exception as e:
        logger.error(f"List reports error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to list reports: {str(e)}")

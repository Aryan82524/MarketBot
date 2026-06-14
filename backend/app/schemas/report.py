"""Report Pydantic schemas for request/response validation."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class ReportResponse(BaseModel):
    """Response schema for a single report."""
    id: str
    title: str
    period_start: datetime
    period_end: datetime
    total_briefs: int
    total_keywords: int
    avg_difficulty_score: float
    briefs_by_intent: Optional[dict] = None
    top_keywords: Optional[list[str]] = None
    campaign_summary: Optional[str] = None
    report_json: Optional[dict] = None
    slack_sent: bool = False
    email_sent: bool = False
    created_at: datetime

    model_config = {"from_attributes": True}


class ReportListResponse(BaseModel):
    """Paginated report list response."""
    success: bool = True
    data: list[ReportResponse]
    total: int
    message: str = "Reports retrieved successfully"


class ReportGenerateResponse(BaseModel):
    """Response after triggering report generation."""
    success: bool = True
    data: dict
    message: str = "Report generation initiated"

"""Report SQLAlchemy model."""

import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Integer, Float, Text, DateTime, Boolean, Index
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class Report(Base):
    """Stores weekly campaign health reports."""

    __tablename__ = "reports"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    period_start: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    period_end: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    total_briefs: Mapped[int] = mapped_column(Integer, default=0)
    total_keywords: Mapped[int] = mapped_column(Integer, default=0)
    avg_difficulty_score: Mapped[float] = mapped_column(Float, default=0.0)
    briefs_by_intent: Mapped[str] = mapped_column(Text, nullable=True)  # JSON object
    top_keywords: Mapped[str] = mapped_column(Text, nullable=True)  # JSON array
    campaign_summary: Mapped[str] = mapped_column(Text, nullable=True)  # Claude-generated
    report_json: Mapped[str] = mapped_column(Text, nullable=True)  # Full report as JSON
    report_html: Mapped[str] = mapped_column(Text, nullable=True)  # HTML email template
    slack_sent: Mapped[bool] = mapped_column(Boolean, default=False)
    email_sent: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    __table_args__ = (
        Index("ix_reports_created_at", "created_at"),
        Index("ix_reports_period", "period_start", "period_end"),
    )

    def __repr__(self) -> str:
        return f"<Report(title='{self.title}', created_at='{self.created_at}')>"

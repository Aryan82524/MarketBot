"""Brief SQLAlchemy model."""

import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Integer, Text, DateTime, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Brief(Base):
    """Stores AI-generated SEO content briefs."""

    __tablename__ = "briefs"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    keyword_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("keywords.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    meta_description: Mapped[str] = mapped_column(Text, nullable=True)
    target_keyword: Mapped[str] = mapped_column(String(500), nullable=False, index=True)
    secondary_keywords: Mapped[str] = mapped_column(Text, nullable=True)  # JSON array
    suggested_h1: Mapped[str] = mapped_column(String(500), nullable=True)
    content_outline: Mapped[str] = mapped_column(Text, nullable=True)  # JSON array
    word_count_target: Mapped[int] = mapped_column(Integer, default=1800)
    cta: Mapped[str] = mapped_column(Text, nullable=True)
    internal_linking_suggestions: Mapped[str] = mapped_column(Text, nullable=True)  # JSON array
    tone: Mapped[str] = mapped_column(String(100), nullable=True)
    competitor_angles: Mapped[str] = mapped_column(Text, nullable=True)  # JSON array
    search_intent: Mapped[str] = mapped_column(String(50), nullable=True)
    target_audience: Mapped[str] = mapped_column(String(255), nullable=True)
    status: Mapped[str] = mapped_column(
        String(20), default="draft", nullable=False, index=True
    )  # draft / approved / published
    full_brief_json: Mapped[str] = mapped_column(Text, nullable=True)  # Complete Claude response
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    keyword = relationship("Keyword", backref="briefs", lazy="selectin")

    __table_args__ = (
        Index("ix_briefs_status_created", "status", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<Brief(title='{self.title}', status='{self.status}')>"

"""Keyword SQLAlchemy model."""

import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Integer, Float, Boolean, Text, DateTime, Index
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class Keyword(Base):
    """Stores researched keywords with SEO analysis data."""

    __tablename__ = "keywords"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    keyword: Mapped[str] = mapped_column(String(500), nullable=False, index=True)
    topic: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    search_intent: Mapped[str] = mapped_column(
        String(50), nullable=True
    )  # informational / transactional / navigational
    difficulty_score: Mapped[float] = mapped_column(Float, nullable=True)
    recommended: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    reason: Mapped[str] = mapped_column(Text, nullable=True)
    search_volume: Mapped[int] = mapped_column(Integer, nullable=True)
    trend_data: Mapped[str] = mapped_column(Text, nullable=True)  # JSON string
    serp_results: Mapped[str] = mapped_column(Text, nullable=True)  # JSON string
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    __table_args__ = (
        Index("ix_keywords_topic_recommended", "topic", "recommended"),
        Index("ix_keywords_created_at", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<Keyword(keyword='{self.keyword}', topic='{self.topic}', recommended={self.recommended})>"

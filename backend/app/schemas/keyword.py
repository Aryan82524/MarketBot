"""Keyword Pydantic schemas for request/response validation."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class KeywordResearchRequest(BaseModel):
    """Request body for keyword research."""
    topic: str = Field(..., min_length=1, max_length=255, description="Topic to research keywords for")
    limit: int = Field(default=20, ge=1, le=100, description="Max number of keywords to fetch")


class KeywordAnalysis(BaseModel):
    """Single keyword analysis from Claude."""
    keyword: str
    search_intent: str
    difficulty_score: float = Field(ge=1, le=10)
    recommended: bool
    reason: str


class KeywordResponse(BaseModel):
    """Response schema for a single keyword."""
    id: str
    keyword: str
    topic: str
    search_intent: Optional[str] = None
    difficulty_score: Optional[float] = None
    recommended: bool = False
    reason: Optional[str] = None
    search_volume: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class KeywordListResponse(BaseModel):
    """Paginated keyword list response."""
    success: bool = True
    data: list[KeywordResponse]
    total: int
    message: str = "Keywords retrieved successfully"


class KeywordResearchResponse(BaseModel):
    """Response after triggering keyword research."""
    success: bool = True
    data: dict
    message: str = "Keyword research initiated"

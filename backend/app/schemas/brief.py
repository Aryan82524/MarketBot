"""Brief Pydantic schemas for request/response validation."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class ContentOutlineSection(BaseModel):
    """A single section of the content outline."""
    section: str
    talking_points: list[str]


class BriefGenerateRequest(BaseModel):
    """Request body for brief generation."""
    keyword_id: str = Field(..., description="ID of the keyword to generate brief for")
    target_audience: str = Field(default="general", max_length=255, description="Target audience for the brief")


class BriefStatusUpdate(BaseModel):
    """Request body for updating brief status."""
    status: str = Field(..., pattern="^(draft|approved|published)$", description="New status for the brief")


class BriefDetailResponse(BaseModel):
    """Full brief detail response."""
    id: str
    keyword_id: str
    title: str
    meta_description: Optional[str] = None
    target_keyword: str
    secondary_keywords: Optional[list[str]] = None
    suggested_h1: Optional[str] = None
    content_outline: Optional[list[ContentOutlineSection]] = None
    word_count_target: int = 1800
    cta: Optional[str] = None
    internal_linking_suggestions: Optional[list[str]] = None
    tone: Optional[str] = None
    competitor_angles: Optional[list[str]] = None
    search_intent: Optional[str] = None
    target_audience: Optional[str] = None
    status: str = "draft"
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class BriefListItem(BaseModel):
    """Brief list item (less detail than full)."""
    id: str
    title: str
    target_keyword: str
    search_intent: Optional[str] = None
    status: str
    word_count_target: int
    created_at: datetime

    model_config = {"from_attributes": True}


class BriefListResponse(BaseModel):
    """Paginated brief list response."""
    success: bool = True
    data: list[BriefListItem]
    total: int
    message: str = "Briefs retrieved successfully"


class BriefSingleResponse(BaseModel):
    """Single brief response wrapper."""
    success: bool = True
    data: BriefDetailResponse
    message: str = "Brief retrieved successfully"


class BriefGenerateResponse(BaseModel):
    """Response after triggering brief generation."""
    success: bool = True
    data: dict
    message: str = "Brief generation initiated"

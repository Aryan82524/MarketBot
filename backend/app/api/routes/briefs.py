"""Brief API routes."""

import json
import logging
from typing import Optional

from fastapi import APIRouter, Query, HTTPException
from sqlalchemy import select, func

from app.api.deps import DbSession, CurrentUser
from app.agents.brief_agent import BriefAgent
from app.models.brief import Brief
from app.schemas.brief import (
    BriefGenerateRequest,
    BriefGenerateResponse,
    BriefListResponse,
    BriefListItem,
    BriefSingleResponse,
    BriefDetailResponse,
    BriefStatusUpdate,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/briefs", tags=["Briefs"])


@router.post("/generate", response_model=BriefGenerateResponse)
async def generate_brief(
    request: BriefGenerateRequest,
    db: DbSession,
    user: CurrentUser,
):
    """Generate an SEO content brief for a keyword using Claude AI."""
    try:
        agent = BriefAgent()
        result = await agent.generate(
            keyword_id=str(request.keyword_id),
            target_audience=request.target_audience,
            db=db,
        )

        return BriefGenerateResponse(
            success=True,
            data=result,
            message=f"Brief generated successfully for '{result.get('target_keyword', '')}'",
        )

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Brief generation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Brief generation failed: {str(e)}")


@router.get("/", response_model=BriefListResponse)
async def list_briefs(
    db: DbSession,
    user: CurrentUser,
    status: Optional[str] = Query(None, description="Filter by status (draft/approved/published)"),
    intent: Optional[str] = Query(None, description="Filter by search intent"),
    limit: int = Query(50, ge=1, le=200, description="Max results"),
    offset: int = Query(0, ge=0, description="Result offset"),
):
    """List all generated briefs with optional filters."""
    try:
        query = select(Brief)

        if status:
            query = query.where(Brief.status == status)
        if intent:
            query = query.where(Brief.search_intent == intent)

        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0

        # Apply pagination and ordering
        query = query.order_by(Brief.created_at.desc()).limit(limit).offset(offset)
        result = await db.execute(query)
        briefs = result.scalars().all()

        return BriefListResponse(
            success=True,
            data=[BriefListItem.model_validate(b) for b in briefs],
            total=total,
            message=f"Retrieved {len(briefs)} briefs",
        )

    except Exception as e:
        logger.error(f"List briefs error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to list briefs: {str(e)}")


@router.get("/{brief_id}", response_model=BriefSingleResponse)
async def get_brief(
    brief_id: str,
    db: DbSession,
    user: CurrentUser,
):
    """Get a single brief by ID with full details."""
    try:
        result = await db.execute(select(Brief).where(Brief.id == str(brief_id)))
        brief = result.scalar_one_or_none()

        if not brief:
            raise HTTPException(status_code=404, detail=f"Brief with ID {brief_id} not found")

        # Parse JSON fields for response
        brief_response = BriefDetailResponse(
            id=brief.id,
            keyword_id=brief.keyword_id,
            title=brief.title,
            meta_description=brief.meta_description,
            target_keyword=brief.target_keyword,
            secondary_keywords=json.loads(brief.secondary_keywords) if brief.secondary_keywords else None,
            suggested_h1=brief.suggested_h1,
            content_outline=json.loads(brief.content_outline) if brief.content_outline else None,
            word_count_target=brief.word_count_target,
            cta=brief.cta,
            internal_linking_suggestions=json.loads(brief.internal_linking_suggestions) if brief.internal_linking_suggestions else None,
            tone=brief.tone,
            competitor_angles=json.loads(brief.competitor_angles) if brief.competitor_angles else None,
            search_intent=brief.search_intent,
            target_audience=brief.target_audience,
            status=brief.status,
            created_at=brief.created_at,
            updated_at=brief.updated_at,
        )

        return BriefSingleResponse(
            success=True,
            data=brief_response,
            message="Brief retrieved successfully",
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get brief error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get brief: {str(e)}")


@router.patch("/{brief_id}/status")
async def update_brief_status(
    brief_id: str,
    request: BriefStatusUpdate,
    db: DbSession,
    user: CurrentUser,
):
    """Update the status of a brief (draft/approved/published)."""
    try:
        result = await db.execute(select(Brief).where(Brief.id == str(brief_id)))
        brief = result.scalar_one_or_none()

        if not brief:
            raise HTTPException(status_code=404, detail=f"Brief with ID {brief_id} not found")

        brief.status = request.status
        await db.commit()

        return {
            "success": True,
            "data": {
                "id": str(brief.id),
                "status": brief.status,
            },
            "message": f"Brief status updated to '{request.status}'",
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Update brief status error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to update brief status: {str(e)}")

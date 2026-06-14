"""Keyword API routes."""

import logging
from typing import Optional
from fastapi import APIRouter, Query, HTTPException

from app.api.deps import DbSession, CurrentUser
from app.agents.keyword_agent import KeywordAgent
from app.models.keyword import Keyword
from app.schemas.keyword import (
    KeywordResearchRequest,
    KeywordResearchResponse,
    KeywordListResponse,
    KeywordResponse,
)
from sqlalchemy import select, func

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/keywords", tags=["Keywords"])


@router.post("/research", response_model=KeywordResearchResponse)
async def research_keywords(
    request: KeywordResearchRequest,
    db: DbSession,
    user: CurrentUser,
):
    """
    Trigger keyword research for a given topic.
    Uses PyTrends + SerpAPI + Claude to analyze and store keywords.
    """
    try:
        agent = KeywordAgent()
        results = await agent.research(
            topic=request.topic,
            limit=request.limit,
            db=db,
        )

        return KeywordResearchResponse(
            success=True,
            data={
                "topic": request.topic,
                "keywords_analyzed": len(results),
                "keywords": results,
            },
            message=f"Successfully analyzed {len(results)} keywords for '{request.topic}'",
        )

    except Exception as e:
        logger.error(f"Keyword research error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Keyword research failed: {str(e)}")


@router.get("/", response_model=KeywordListResponse)
async def list_keywords(
    db: DbSession,
    user: CurrentUser,
    topic: Optional[str] = Query(None, description="Filter by topic"),
    recommended: Optional[bool] = Query(None, description="Filter by recommended status"),
    intent: Optional[str] = Query(None, description="Filter by search intent"),
    limit: int = Query(50, ge=1, le=200, description="Max results"),
    offset: int = Query(0, ge=0, description="Result offset"),
):
    """List all keywords with optional filters."""
    try:
        query = select(Keyword)

        if topic:
            query = query.where(Keyword.topic == topic)
        if recommended is not None:
            query = query.where(Keyword.recommended == recommended)
        if intent:
            query = query.where(Keyword.search_intent == intent)

        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0

        # Apply pagination and ordering
        query = query.order_by(Keyword.created_at.desc()).limit(limit).offset(offset)
        result = await db.execute(query)
        keywords = result.scalars().all()

        return KeywordListResponse(
            success=True,
            data=[KeywordResponse.model_validate(kw) for kw in keywords],
            total=total,
            message=f"Retrieved {len(keywords)} keywords",
        )

    except Exception as e:
        logger.error(f"List keywords error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to list keywords: {str(e)}")

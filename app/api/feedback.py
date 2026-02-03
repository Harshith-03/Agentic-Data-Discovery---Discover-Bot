"""
Feedback API
Endpoints for user feedback on discovery results.
"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.services.feedback_service import feedback_service

router = APIRouter()


class FeedbackRequest(BaseModel):
    """Request model for submitting feedback."""
    query_text: str = Field(..., description="The original search query")
    suggested_table_id: Optional[int] = Field(None, description="ID of the suggested table")
    is_helpful: bool = Field(..., description="Whether the suggestion was helpful (thumbs up/down)")
    user_id: Optional[str] = Field(None, description="User identifier")
    comment: Optional[str] = Field(None, description="Optional user comment", max_length=1000)
    query_log_id: Optional[int] = Field(None, description="Reference to the query log")


class FeedbackResponse(BaseModel):
    """Response model for feedback submission."""
    success: bool
    feedback_id: Optional[int] = None
    message: str


@router.post("/submit", response_model=FeedbackResponse)
async def submit_feedback(
    request: FeedbackRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Submit feedback on a discovery result.
    
    Use this to indicate whether a suggested table was helpful (👍) or not (👎).
    Your feedback helps improve the discovery system.
    """
    result = await feedback_service.submit_feedback(
        session=db,
        query_text=request.query_text,
        suggested_table_id=request.suggested_table_id,
        is_helpful=request.is_helpful,
        user_id=request.user_id,
        comment=request.comment,
        query_log_id=request.query_log_id
    )
    
    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error"))
    
    return result


@router.get("/stats")
async def get_feedback_stats(
    days: int = 30,
    db: AsyncSession = Depends(get_db)
):
    """
    Get feedback statistics for a time period.
    
    Shows satisfaction rate and feedback trends.
    """
    return await feedback_service.get_feedback_stats(
        session=db,
        days=days
    )


@router.get("/problematic-queries")
async def get_problematic_queries(
    limit: int = 20,
    db: AsyncSession = Depends(get_db)
):
    """
    Get queries that received negative feedback.
    
    Useful for identifying areas where the discovery system needs improvement.
    """
    return await feedback_service.get_problematic_queries(
        session=db,
        limit=limit
    )

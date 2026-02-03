"""
Feedback Service
Handles user feedback on discovery results for continuous improvement.
"""

from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from app.database.models import Feedback, Table, QueryLog


class FeedbackService:
    """Service for managing user feedback on discovery results."""
    
    async def submit_feedback(
        self,
        session: AsyncSession,
        query_text: str,
        suggested_table_id: Optional[int],
        is_helpful: bool,
        user_id: Optional[str] = None,
        comment: Optional[str] = None,
        query_log_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Submit user feedback for a discovery result.
        
        Args:
            session: Database session
            query_text: The original query
            suggested_table_id: ID of the suggested table
            is_helpful: Whether the suggestion was helpful (thumbs up/down)
            user_id: Optional user identifier
            comment: Optional user comment
            query_log_id: Optional reference to the query log
            
        Returns:
            Confirmation of feedback submission
        """
        try:
            feedback = Feedback(
                query_log_id=query_log_id,
                user_id=user_id,
                query_text=query_text,
                suggested_table_id=suggested_table_id,
                is_helpful=is_helpful,
                comment=comment
            )
            session.add(feedback)
            await session.flush()
            
            # If feedback is positive, boost the table's relevance
            if is_helpful and suggested_table_id:
                await self._boost_table_relevance(session, suggested_table_id)
            
            logger.info(f"Feedback submitted: {'Positive' if is_helpful else 'Negative'}")
            
            return {
                "success": True,
                "feedback_id": feedback.id,
                "message": "Thank you for your feedback!"
            }
            
        except Exception as e:
            logger.error(f"Error submitting feedback: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _boost_table_relevance(
        self, 
        session: AsyncSession, 
        table_id: int
    ):
        """Increase a table's query count based on positive feedback."""
        result = await session.execute(
            select(Table).where(Table.id == table_id)
        )
        table = result.scalar_one_or_none()
        
        if table:
            # Boost query count to increase priority
            table.query_count = (table.query_count or 0) + 10
            table.last_queried_at = datetime.utcnow()
    
    async def get_feedback_stats(
        self,
        session: AsyncSession,
        days: int = 30
    ) -> Dict[str, Any]:
        """
        Get feedback statistics for a time period.
        
        Args:
            session: Database session
            days: Number of days to look back
            
        Returns:
            Feedback statistics
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        # Total feedback count
        total_result = await session.execute(
            select(func.count(Feedback.id))
            .where(Feedback.created_at >= cutoff_date)
        )
        total_count = total_result.scalar_one()
        
        # Positive feedback count
        positive_result = await session.execute(
            select(func.count(Feedback.id))
            .where(
                and_(
                    Feedback.created_at >= cutoff_date,
                    Feedback.is_helpful == True
                )
            )
        )
        positive_count = positive_result.scalar_one()
        
        # Negative feedback count
        negative_count = total_count - positive_count
        
        # Calculate satisfaction rate
        satisfaction_rate = (positive_count / total_count * 100) if total_count > 0 else 0
        
        # Get recent feedback with comments
        recent_comments_result = await session.execute(
            select(Feedback)
            .where(
                and_(
                    Feedback.created_at >= cutoff_date,
                    Feedback.comment != None
                )
            )
            .order_by(Feedback.created_at.desc())
            .limit(10)
        )
        recent_comments = recent_comments_result.scalars().all()
        
        return {
            "period_days": days,
            "total_feedback": total_count,
            "positive_feedback": positive_count,
            "negative_feedback": negative_count,
            "satisfaction_rate": round(satisfaction_rate, 2),
            "recent_comments": [
                {
                    "query": fb.query_text[:100],
                    "is_helpful": fb.is_helpful,
                    "comment": fb.comment,
                    "created_at": fb.created_at.isoformat()
                }
                for fb in recent_comments
            ]
        }
    
    async def get_problematic_queries(
        self,
        session: AsyncSession,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Get queries with negative feedback for improvement.
        
        Args:
            session: Database session
            limit: Maximum number of results
            
        Returns:
            List of queries with negative feedback
        """
        result = await session.execute(
            select(Feedback)
            .where(Feedback.is_helpful == False)
            .order_by(Feedback.created_at.desc())
            .limit(limit)
        )
        feedback_list = result.scalars().all()
        
        problematic = []
        for fb in feedback_list:
            table_name = None
            if fb.suggested_table_id:
                table_result = await session.execute(
                    select(Table.name).where(Table.id == fb.suggested_table_id)
                )
                table_name = table_result.scalar_one_or_none()
            
            problematic.append({
                "query": fb.query_text,
                "suggested_table": table_name,
                "comment": fb.comment,
                "user_id": fb.user_id,
                "created_at": fb.created_at.isoformat()
            })
        
        return problematic


# Singleton instance
feedback_service = FeedbackService()

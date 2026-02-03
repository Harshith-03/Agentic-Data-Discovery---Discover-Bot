"""
Health Check API
Provides health and status endpoints.
"""

from fastapi import APIRouter
from datetime import datetime

from app.config import settings

router = APIRouter()


@router.get("/health")
async def health_check():
    """Check if the application is running."""
    return {
        "status": "healthy",
        "service": settings.app_name,
        "version": settings.app_version,
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/status")
async def status():
    """Get detailed application status."""
    return {
        "status": "running",
        "environment": settings.app_env,
        "gemini_configured": bool(settings.gemini_api_key and settings.gemini_api_key != "your_gemini_api_key_here"),
        "timestamp": datetime.utcnow().isoformat()
    }

"""
Agentic Data Discovery Bot - Main Application Entry Point
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
import os

from app.config import settings
from app.api import discovery, feedback, catalog, health
from app.database.connection import init_database
from app.services.metadata_loader import load_sample_data
from loguru import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler for startup and shutdown."""
    logger.info("Starting Agentic Data Discovery Bot...")
    
    # Initialize database
    await init_database()
    
    # Load sample data
    await load_sample_data()
    
    logger.info("Application started successfully!")
    yield
    
    logger.info("Shutting down application...")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    description="AI-powered data discovery bot for Snowflake metadata exploration",
    version=settings.app_version,
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_path = os.path.join(os.path.dirname(__file__), "..", "frontend", "static")
if os.path.exists(static_path):
    app.mount("/static", StaticFiles(directory=static_path), name="static")

# Include API routers
app.include_router(health.router, prefix="/api", tags=["Health"])
app.include_router(discovery.router, prefix="/api/discovery", tags=["Discovery"])
app.include_router(feedback.router, prefix="/api/feedback", tags=["Feedback"])
app.include_router(catalog.router, prefix="/api/catalog", tags=["Catalog"])


@app.get("/", include_in_schema=False)
async def serve_frontend():
    """Serve the frontend application."""
    frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend", "index.html")
    return FileResponse(frontend_path)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=settings.app_port, reload=settings.app_debug)

"""
Database Connection Module
Handles async database connection and session management.
"""

import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.models import Base
from app.config import settings
from loguru import logger


# Ensure data directory exists
data_dir = os.path.join(os.path.dirname(__file__), "..", "..", "data")
os.makedirs(data_dir, exist_ok=True)

# Create async engine
engine = create_async_engine(
    settings.database_url,
    echo=settings.app_debug,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

# Create async session factory
async_session = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)


async def init_database():
    """Initialize database and create all tables."""
    logger.info("Initializing database...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database initialized successfully!")


async def get_session() -> AsyncSession:
    """Get database session."""
    async with async_session() as session:
        yield session


async def get_db():
    """Dependency for FastAPI routes."""
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

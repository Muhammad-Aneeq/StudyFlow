"""
Database configuration and session management for StudyFlow backend.

Provides async SQLModel engine with connection pooling for Neon Serverless PostgreSQL.
"""

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel

from app.config import settings

# Create async engine with connection pooling
# pool_pre_ping=True ensures connections are verified before use
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,  # Log SQL queries in debug mode
    pool_size=5,  # Connection pool size (Neon recommends 5-10)
    max_overflow=10,  # Max connections beyond pool_size
    pool_pre_ping=True,  # Verify connections before use (important for serverless)
    pool_recycle=3600,  # Recycle connections after 1 hour
)

# Create async session factory
async_session_maker = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False, autocommit=False, autoflush=False
)


async def init_db() -> None:
    """
    Initialize database tables.

    Creates all tables defined in SQLModel metadata.
    Only used in development/testing - production uses Alembic migrations.
    """
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency for FastAPI to get database session.

    Yields async session and ensures proper cleanup.
    Use as FastAPI dependency: session: AsyncSession = Depends(get_session)

    Yields:
        AsyncSession: Database session for request lifecycle
    """
    async with async_session_maker() as session:
        try:
            yield session
        finally:
            await session.close()

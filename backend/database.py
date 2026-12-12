"""
AI Money Machine OS (AMMOS) - Database Engine & Async Session Factory
Version: 1.0
Async SQLAlchemy 2.0 configuration for Supabase PostgreSQL.
"""

from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase
from backend.config import settings
from backend.logging import logger


def build_async_engine(database_url: str = settings.DATABASE_URL):
    """Build async engine supporting both PostgreSQL (asyncpg) and SQLite (aiosqlite)."""
    is_sqlite = database_url.startswith("sqlite")
    kwargs = {
        "echo": False if settings.ENVIRONMENT.value == "production" else False,
    }
    if is_sqlite:
        kwargs["connect_args"] = {"check_same_thread": False}
    else:
        kwargs.update({
            "pool_size": settings.DATABASE_POOL_SIZE,
            "max_overflow": settings.DATABASE_MAX_OVERFLOW,
            "pool_pre_ping": True,
        })
    return create_async_engine(database_url, **kwargs)


# Create async engine with connection pooling settings
async_engine = build_async_engine(settings.DATABASE_URL)

# Async session factory
AsyncSessionFactory = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)


class Base(DeclarativeBase):
    """Master Base class for all ORM models across all AMMOS schema groups."""
    pass


async def init_db_schema() -> None:
    """Ensure all registered SQLAlchemy ORM metadata tables exist when running local/clean DB."""
    import backend.models  # noqa: F401
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency provider yielding async SQLAlchemy session with auto-commit & rollback on error."""
    async with AsyncSessionFactory() as session:
        try:
            yield session
            await session.commit()
        except Exception as exc:
            await session.rollback()
            logger.error("Database transaction rolled back due to error", error=str(exc))
            raise exc
        finally:
            await session.close()

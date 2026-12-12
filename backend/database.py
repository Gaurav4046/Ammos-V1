"""
AI Money Machine OS (AMMOS) - Database Engine & Async Session Factory
Version: 1.0
Async SQLAlchemy 2.0 configuration for Supabase PostgreSQL.
"""

import ssl as _ssl
from typing import AsyncGenerator, Dict, Any, Tuple
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase
from backend.config import settings
from backend.logging import logger


def prepare_async_database_url(database_url: str) -> Tuple[str, Dict[str, Any]]:
    """
    Normalize cloud PostgreSQL URLs (Render/Neon/Supabase/Railway) for asyncpg.
    Strips unsupported libpq query params like sslmode/channel_binding and maps TLS options to connect_args['ssl'].
    """
    url = (database_url or "").strip()
    if url.startswith("postgres://"):
        url = "postgresql+asyncpg://" + url[len("postgres://"):]
    elif url.startswith("postgresql://"):
        url = "postgresql+asyncpg://" + url[len("postgresql://"):]

    if url.startswith("sqlite"):
        return url, {"check_same_thread": False}

    connect_args: Dict[str, Any] = {}
    parsed = urlsplit(url)
    if parsed.query:
        kept_params = []
        sslmode_val = None
        ssl_val = None
        for k, v in parse_qsl(parsed.query, keep_blank_values=True):
            kl = k.lower()
            if kl == "sslmode":
                sslmode_val = v.lower()
            elif kl == "channel_binding":
                continue
            elif kl == "ssl":
                ssl_val = v.lower()
            else:
                kept_params.append((k, v))

        if sslmode_val in {"verify-ca", "verify-full"}:
            connect_args["ssl"] = _ssl.create_default_context()
        elif sslmode_val in {"require", "prefer", "allow"} or ssl_val in {"true", "1", "require"}:
            connect_args["ssl"] = "require"

        new_query = urlencode(kept_params)
        url = urlunsplit((parsed.scheme, parsed.netloc, parsed.path, new_query, parsed.fragment))

    return url, connect_args


def build_async_engine(database_url: str = settings.DATABASE_URL):
    """Build async engine supporting both PostgreSQL (asyncpg + SSL) and SQLite (aiosqlite)."""
    clean_url, connect_args = prepare_async_database_url(database_url)
    is_sqlite = clean_url.startswith("sqlite")
    kwargs: Dict[str, Any] = {
        "echo": False,
        "connect_args": connect_args,
    }
    if not is_sqlite:
        kwargs.update({
            "pool_size": settings.DATABASE_POOL_SIZE,
            "max_overflow": settings.DATABASE_MAX_OVERFLOW,
            "pool_pre_ping": True,
        })
    return create_async_engine(clean_url, **kwargs)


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

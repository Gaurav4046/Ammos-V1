"""
AI Money Machine OS (AMMOS) - Database Engine & Async Session Factory
Version: 1.0
Async SQLAlchemy 2.0 configuration for Supabase PostgreSQL.
"""

import ssl as _ssl
from typing import AsyncGenerator, Dict, Any, Tuple
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from sqlalchemy import text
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


async def _apply_identity_schema_parity(conn) -> None:
    """Create missing identity tables and add missing PostgreSQL soft-delete columns on an open AsyncConnection."""
    from backend.models import identity as _identity_models  # noqa: F401

    identity_tables = [
        _identity_models.User.__table__,
        _identity_models.Role.__table__,
        _identity_models.Permission.__table__,
        _identity_models.UserRole.__table__,
        _identity_models.RolePermission.__table__,
        _identity_models.Session.__table__,
        _identity_models.APIKey.__table__,
        _identity_models.UserMetadata.__table__,
    ]
    await conn.run_sync(lambda sync_conn: Base.metadata.create_all(sync_conn, tables=identity_tables))
    if conn.dialect.name == "postgresql":
        for ddl in (
            "ALTER TABLE users ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN NOT NULL DEFAULT FALSE",
            "ALTER TABLE users ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP WITH TIME ZONE NULL",
            "ALTER TABLE users ADD COLUMN IF NOT EXISTS deleted_by UUID NULL",
            "CREATE INDEX IF NOT EXISTS idx_users_is_deleted ON users(is_deleted)",
            "ALTER TABLE roles ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN NOT NULL DEFAULT FALSE",
            "ALTER TABLE roles ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP WITH TIME ZONE NULL",
            "CREATE INDEX IF NOT EXISTS idx_roles_is_deleted ON roles(is_deleted)",
            "ALTER TABLE api_keys ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN NOT NULL DEFAULT FALSE",
            "ALTER TABLE api_keys ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP WITH TIME ZONE NULL",
            "CREATE INDEX IF NOT EXISTS idx_api_keys_is_deleted ON api_keys(is_deleted)",
        ):
            await conn.execute(text(ddl))


async def ensure_identity_schema_parity(target_engine=None, conn=None) -> None:
    """
    Idempotently create missing identity tables and ensure PostgreSQL `users`, `roles`,
    and `api_keys` include soft-delete columns (`is_deleted`, `deleted_at`, `deleted_by`)
    matching ORM models so existing Render PostgreSQL DBs never fail with UndefinedColumnError.
    """
    if conn is not None:
        await _apply_identity_schema_parity(conn)
        return
    eng = target_engine or async_engine
    async with eng.begin() as managed_conn:
        await _apply_identity_schema_parity(managed_conn)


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

"""
AI Money Machine OS (AMMOS) - FastAPI Dependency Injection Providers
Version: 1.0
Provides reusable dependency providers for request context, auth tokens, and services.
"""

from typing import AsyncGenerator
from fastapi import Header
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database import get_db
from backend.logging import set_correlation_id, get_correlation_id
import uuid


async def get_request_correlation_id(
    x_correlation_id: str = Header(default=None, alias="X-Correlation-ID")
) -> str:
    """
    Extract X-Correlation-ID header from incoming HTTP request.
    If not provided, generate a fresh UUID v4 and inject into ContextVar.
    """
    corr_id = x_correlation_id or f"corr_{uuid.uuid4()}"
    set_correlation_id(corr_id)
    return corr_id


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Dependency provider delegating to real async SQLAlchemy session."""
    async for session in get_db():
        yield session

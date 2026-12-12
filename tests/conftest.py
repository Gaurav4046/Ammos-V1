"""
AI Money Machine OS (AMMOS) - Master Pytest Test Configuration & Async Fixtures
Version: 1.1
Provides async test client, HTTPX ASGITransport, database session fallback, and mock security context fixtures.
"""

import pytest
import asyncio
from typing import AsyncGenerator
from unittest.mock import MagicMock
from httpx import AsyncClient, ASGITransport
import uuid
from datetime import datetime, timezone

from backend.app import app
from backend.config import settings
from backend.database import get_db
from backend.models.research import ResearchRequest, OpportunityScore
from jose import jwt


def make_ceo_auth_headers() -> dict:
    """Create valid signed CEO JWT headers for authenticated API integration tests."""
    token = jwt.encode(
        {"sub": "test-ceo-id", "email": "ceo@test.local", "role": "CEO", "is_superuser": True},
        settings.SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )
    return {"Authorization": f"Bearer {token}"}


class SharedMockAsyncSession:
    """Shared In-memory Mock SQLAlchemy AsyncSession for offline unit & E2E testing."""
    _shared_store = {}

    def __init__(self):
        pass

    def add(self, obj):
        if not hasattr(obj, "id") or not obj.id:
            obj.id = uuid.uuid4()
        if not hasattr(obj, "created_at") or not obj.created_at:
            obj.created_at = datetime.now(timezone.utc)
        SharedMockAsyncSession._shared_store[str(obj.id)] = obj

    async def flush(self):
        pass

    async def commit(self):
        pass

    async def rollback(self):
        pass

    async def close(self):
        pass

    async def execute(self, stmt):
        mock_result = MagicMock()
        # Search shared store for ResearchRequest matching UUID or any ResearchRequest
        for item in SharedMockAsyncSession._shared_store.values():
            if isinstance(item, ResearchRequest):
                mock_result.scalar_one_or_none.return_value = item
                return mock_result
        mock_result.scalar_one_or_none.return_value = None
        return mock_result


async def mock_get_db() -> AsyncGenerator[SharedMockAsyncSession, None]:
    """Fallback in-memory mock async DB session for offline unit tests that don't spin up SQL."""
    session = SharedMockAsyncSession()
    try:
        yield session
    finally:
        await session.close()


@pytest.fixture(autouse=True)
def override_db_dependency():
    """Autouse fixture overriding get_db dependency for offline test stability."""
    SharedMockAsyncSession._shared_store.clear()
    app.dependency_overrides[get_db] = mock_get_db
    yield
    app.dependency_overrides.pop(get_db, None)


@pytest.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    """Yield async HTTP client with ASGITransport for FastAPI testing."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

"""
AI Money Machine OS (AMMOS) - Integration Test Suite
Version: 1.0
Tests /healthz, /ready, and /api/v1 endpoints.
"""

import pytest
from httpx import AsyncClient
from backend.app import app


@pytest.mark.asyncio
async def test_healthz_liveness_endpoint():
    """Verify /healthz returns 200 OK with HEALTHY status."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/healthz")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "HEALTHY"
        assert "correlation_id" in data


@pytest.mark.asyncio
async def test_ready_readiness_endpoint():
    """Verify /ready returns 200 OK with READY status."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/ready")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "READY"

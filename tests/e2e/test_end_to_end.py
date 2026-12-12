"""
AI Money Machine OS (AMMOS) - End-to-End System Test Suite
Version: 1.1
Executes full E2E lifecycle: Research Request Submission -> AI Analysis -> QA Score Gate -> Approval Decision.
"""

import pytest
from httpx import AsyncClient, ASGITransport
from backend.app import app
from backend.constants import MIN_QUALITY_SCORE


import pytest
from httpx import AsyncClient, ASGITransport
from jose import jwt
from backend.app import app
from backend.config import settings
from backend.constants import MIN_QUALITY_SCORE


@pytest.mark.asyncio
async def test_full_e2e_opportunity_discovery_lifecycle():
    """Verify complete End-to-End Opportunity Discovery Workflow Pipeline with valid JWT auth."""
    token = jwt.encode(
        {"sub": "test-ceo-id", "email": "ceo@ydb.ai", "role": "CEO", "is_superuser": True},
        settings.SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )
    headers = {"Authorization": f"Bearer {token}"}

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Step 1: Health Check Probe
        health = await client.get("/healthz")
        assert health.status_code == 200

        # Step 2: Submit Research Request
        payload = {
            "topic": "Digital Planner Templates 2026",
            "target_niche": "Etsy Printables",
        }
        submit_res = await client.post("/api/v1/research/submit", json=payload, headers=headers)
        assert submit_res.status_code == 201
        req_data = submit_res.json()
        assert "id" in req_data
        request_id = req_data["id"]

        # Step 3: Evaluate Opportunity Score
        eval_res = await client.post(f"/api/v1/research/{request_id}/evaluate", headers=headers)
        assert eval_res.status_code == 200
        score_data = eval_res.json()
        assert score_data["score"] >= MIN_QUALITY_SCORE
        assert score_data["recommendation"] == "APPROVED"

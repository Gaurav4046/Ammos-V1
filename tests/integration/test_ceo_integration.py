"""
AI Money Machine OS (AMMOS) v2 - CEO Intelligence Integration Test Suite
Tests REST API endpoints for CEO Unified Dashboard, Morning Brief, Knowledge Graph Queries,
Financials, Company Health, Analytics, Predictions, Strategic Decisions, and Command Center.
"""

import pytest
from httpx import AsyncClient, ASGITransport
from backend.app import app
from tests.conftest import make_ceo_auth_headers


@pytest.mark.asyncio
async def test_ceo_unified_dashboard_endpoint():
    """Verify CEO Unified Single-Screen Dashboard endpoint."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test", headers=make_ceo_auth_headers()) as client:
        res = await client.get("/api/v1/ceo/dashboard")
        assert res.status_code == 200
        data = res.json()
        assert "morning_brief" in data
        assert "financial_report" in data
        assert "company_health" in data
        assert "master_brain_decisions" in data
        assert "command_center_status" in data


@pytest.mark.asyncio
async def test_ceo_morning_brief_and_knowledge_graph_endpoints():
    """Verify Morning Brief and Knowledge Graph Query endpoints."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test", headers=make_ceo_auth_headers()) as client:
        # Morning Brief
        res_b = await client.get("/api/v1/ceo/morning-brief")
        assert res_b.status_code == 200
        b_data = res_b.json()
        assert b_data["business_brief"] != ""

        # Knowledge Graph Query
        kg_payload = {"query": "FastAPI"}
        res_kg = await client.post("/api/v1/ceo/knowledge-graph/query", json=kg_payload)
        assert res_kg.status_code == 200
        kg_data = res_kg.json()
        assert len(kg_data["matching_nodes"]) >= 1


@pytest.mark.asyncio
async def test_ceo_financials_and_decisions_endpoints():
    """Verify Financial Intelligence and Master Brain Strategic Decisions endpoints."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test", headers=make_ceo_auth_headers()) as client:
        # Financials
        res_fin = await client.get("/api/v1/ceo/financials")
        assert res_fin.status_code == 200
        fin_data = res_fin.json()
        assert fin_data["valuation_estimate_usd"] >= 0.0

        # Decisions
        res_dec = await client.get("/api/v1/ceo/decisions")
        assert res_dec.status_code == 200
        dec_data = res_dec.json()
        assert len(dec_data) >= 3

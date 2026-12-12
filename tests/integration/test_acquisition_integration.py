"""
AI Money Machine OS (AMMOS) v2 - Client Acquisition Integration Test Suite
Tests REST API endpoints for CEO Acquisition Dashboard, Market Intelligence,
Client Psychology, Opportunity Intelligence 2.0, Competitor Pricing, Outreach, and Learning Loop.
"""

import pytest
from httpx import AsyncClient, ASGITransport
from backend.app import app
from backend.acquisition.models import ClientArchetype
from tests.conftest import make_ceo_auth_headers


@pytest.mark.asyncio
async def test_acquisition_dashboard_endpoint():
    """Verify CEO Client Acquisition Machine Dashboard endpoint."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test", headers=make_ceo_auth_headers()) as client:
        res = await client.get("/api/v1/acquisition/dashboard")
        assert res.status_code == 200
        data = res.json()
        assert "todays_opportunities" in data
        assert "highest_profit_jobs" in data
        assert "highest_win_probability_jobs" in data
        assert "market_trends" in data
        assert "recommended_ceo_actions" in data


@pytest.mark.asyncio
async def test_acquisition_psychology_and_scoring_v2_endpoints():
    """Verify client psychology analysis and 13-dimensional scoring v2 endpoints."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test", headers=make_ceo_auth_headers()) as client:
        # Psychology analysis
        psy_payload = {
            "client_id": "cli_int_01",
            "company_name": "Apex Enterprise Corp",
            "job_title": "Director of Technology",
            "description_text": "Enterprise cloud API integration project"
        }
        res_p = await client.post("/api/v1/acquisition/psychology/analyze", json=psy_payload)
        assert res_p.status_code == 200
        psy_data = res_p.json()
        assert psy_data["persona_type"] == "ENTERPRISE_EXECUTIVE"

        # Evaluate V2 scoring
        sc_payload = {
            "opportunity_id": "opp_int_01",
            "budget_usd": 15000.0,
            "estimated_cost_usd": 7500.0,
            "tech_match_percent": 95.0,
            "competitor_count": 2,
            "client_rating": 4.9
        }
        res_s = await client.post("/api/v1/acquisition/evaluate-v2", json=sc_payload)
        assert res_s.status_code == 200
        sc_data = res_s.json()
        assert sc_data["win_probability"] >= 0.70
        assert sc_data["final_priority_score"] > 0.0


@pytest.mark.asyncio
async def test_acquisition_outreach_and_pricing_endpoints():
    """Verify outreach generation and competitor pricing analysis endpoints."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test", headers=make_ceo_auth_headers()) as client:
        # Competitor pricing
        prc_payload = {
            "opportunity_id": "opp_int_02",
            "client_budget_usd": 8000.0,
            "estimated_cost_usd": 4000.0,
            "category": "AI Automation"
        }
        res_prc = await client.post("/api/v1/acquisition/competitor-pricing", json=prc_payload)
        assert res_prc.status_code == 200
        prc_data = res_prc.json()
        assert prc_data["recommended_bid_usd"] > 0.0

        # Outreach generation
        out_payload = {
            "client_name": "Dave Founder",
            "company_name": "Rocket SaaS",
            "project_topic": "FastAPI Microservices",
            "persona": "STARTUP_FOUNDER"
        }
        res_out = await client.post("/api/v1/acquisition/outreach/generate", json=out_payload)
        assert res_out.status_code == 200
        out_data = res_out.json()
        assert out_data["channel"] == "LINKEDIN"
        assert "Rocket SaaS" in out_data["subject"]

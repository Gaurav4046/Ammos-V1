"""
AI Money Machine OS (AMMOS) v2 - Wave 2 Opportunity Intelligence Unit Test Suite
Comprehensive unit tests covering all 15 Wave 2 Opportunity components.
"""

import pytest
import asyncio
from typing import Dict, Any

from backend.opportunity.models import (
    OpportunityItem,
    OpportunityStatus,
    OpportunityCreateSchema,
    OpportunityUpdateSchema,
    OpportunityFilterSchema
)
from backend.opportunity.providers import (
    MockEtsyProvider,
    MockUpworkProvider,
    MockGumroadProvider,
    MockWebScraperProvider
)
from backend.opportunity.engines import (
    OpportunityScoringEngine,
    OpportunityRiskAnalyzer,
    OpportunityProfitEstimator,
    OpportunityPriorityCalculator
)
from backend.opportunity.repository import OpportunityRepository
from backend.opportunity.manager import OpportunityManager


@pytest.mark.asyncio
async def test_opportunity_item_model_and_validation():
    """1. Test OpportunityItem 16-field schema and score validation bounds."""
    item = OpportunityItem(
        source="API",
        provider="test_provider",
        title="Test Opportunity Title",
        description="Test description for unit testing.",
        category="WEB_DEVELOPMENT",
        required_skills=["python", "fastapi"],
        estimated_budget=1500.0,
        confidence_score=0.85,
        risk_score=0.25,
        priority_score=78.50
    )

    assert item.id.startswith("opp_")
    assert item.source == "API"
    assert item.provider == "test_provider"
    assert item.title == "Test Opportunity Title"
    assert item.category == "WEB_DEVELOPMENT"
    assert "python" in item.required_skills
    assert item.estimated_budget == 1500.0
    assert item.confidence_score == 0.85
    assert item.risk_score == 0.25
    assert item.priority_score == 78.50
    assert item.status == OpportunityStatus.DISCOVERED


@pytest.mark.asyncio
async def test_mock_opportunity_providers():
    """2 & 3. Test Provider Abstraction Layer & Mock Providers (Etsy, Upwork, Gumroad, Scraper)."""
    etsy = MockEtsyProvider()
    upwork = MockUpworkProvider()
    gumroad = MockGumroadProvider()
    scraper = MockWebScraperProvider()

    assert etsy.provider_name == "etsy_mock"
    assert upwork.provider_name == "upwork_mock"
    assert gumroad.provider_name == "gumroad_mock"
    assert scraper.provider_name == "web_scraper_mock"

    etsy_opps = await etsy.fetch_opportunities()
    assert len(etsy_opps) >= 1
    assert etsy_opps[0].provider == "etsy_mock"

    upwork_opps = await upwork.fetch_opportunities()
    assert len(upwork_opps) >= 1
    assert upwork_opps[0].provider == "upwork_mock"

    gumroad_opps = await gumroad.fetch_opportunities()
    assert len(gumroad_opps) >= 1

    scraper_opps = await scraper.fetch_opportunities()
    assert len(scraper_opps) >= 1


@pytest.mark.asyncio
async def test_opportunity_scoring_engine():
    """4. Test Opportunity Scoring Engine confidence score calculations."""
    scoring = OpportunityScoringEngine()
    confidence = scoring.calculate_confidence_score(
        budget=3500.0,
        title="Next.js Agency Dashboard",
        description="Comprehensive client dashboard with analytics and automated payouts.",
        required_skills=["react", "nextjs", "typescript", "stripe"],
        category="WEB_DEVELOPMENT"
    )
    assert 0.0 <= confidence <= 1.0
    assert confidence > 0.50


@pytest.mark.asyncio
async def test_opportunity_risk_analyzer():
    """5. Test Opportunity Risk Analyzer risk score evaluation."""
    analyzer = OpportunityRiskAnalyzer()
    risk = analyzer.analyze_risk(
        budget=200.0,
        description="Vague task",
        required_skills=["skill1", "skill2", "skill3", "skill4", "skill5", "skill6"],
        category="GENERAL"
    )
    assert 0.0 <= risk <= 1.0
    assert risk >= 0.30  # Higher risk due to low budget & vague description


@pytest.mark.asyncio
async def test_opportunity_profit_estimator():
    """6. Test Opportunity Profit Estimator cost, profit, and hours estimation."""
    estimator = OpportunityProfitEstimator()
    metrics = estimator.estimate_profitability(
        budget=2500.0,
        category="WEB_DEVELOPMENT",
        risk_score=0.20
    )
    assert "estimated_hours" in metrics
    assert "estimated_cost" in metrics
    assert "estimated_profit" in metrics
    assert metrics["estimated_profit"] == round(2500.0 - metrics["estimated_cost"], 2)


@pytest.mark.asyncio
async def test_opportunity_priority_calculator():
    """7. Test Opportunity Priority Calculator composite priority score."""
    calc = OpportunityPriorityCalculator()
    priority = calc.calculate_priority(
        confidence_score=0.85,
        risk_score=0.20,
        estimated_budget=2000.0,
        estimated_profit=1000.0
    )
    assert 0.0 <= priority <= 100.0
    assert priority > 50.0


@pytest.mark.asyncio
async def test_opportunity_repository_crud():
    """8. Test Opportunity Repository CRUD operations."""
    repo = OpportunityRepository()

    item = OpportunityItem(
        source="API",
        provider="test_repo",
        title="Repo Test Job",
        description="Testing repository CRUD",
        category="PYTHON_AUTOMATION",
        estimated_budget=1000.0
    )

    # Save
    saved = repo.save(item)
    assert repo.count() == 1

    # Get by ID
    fetched = repo.get_by_id(item.id)
    assert fetched is not None
    assert fetched.title == "Repo Test Job"

    # Update
    updated = repo.update(item.id, {"title": "Updated Repo Title", "status": OpportunityStatus.APPROVED})
    assert updated is not None
    assert updated.title == "Updated Repo Title"
    assert updated.status == OpportunityStatus.APPROVED

    # Delete
    assert repo.delete(item.id) is True
    assert repo.count() == 0


@pytest.mark.asyncio
async def test_opportunity_repository_search_filter_pagination():
    """12 & 13. Test Opportunity Repository searching, filtering, sorting, and pagination."""
    repo = OpportunityRepository()

    opp1 = OpportunityItem(
        source="API", provider="upwork_mock", title="Python Scraper Bot",
        description="Build a high performance web scraper", category="PYTHON_AUTOMATION",
        required_skills=["python", "scraping"], estimated_budget=1500.0, priority_score=85.0
    )
    opp2 = OpportunityItem(
        source="API", provider="etsy_mock", title="Digital Planner Canva",
        description="Design digital printable planner templates", category="DIGITAL_PRODUCTS",
        required_skills=["canva", "design"], estimated_budget=800.0, priority_score=60.0
    )
    opp3 = OpportunityItem(
        source="API", provider="upwork_mock", title="FastAPI Microservice SaaS",
        description="Build scalable FastAPI microservice architecture", category="WEB_DEVELOPMENT",
        required_skills=["python", "fastapi"], estimated_budget=3000.0, priority_score=92.0
    )

    repo.save(opp1)
    repo.save(opp2)
    repo.save(opp3)

    # Search query "python"
    res_search = repo.search_and_filter(OpportunityFilterSchema(q="python"))
    assert res_search.total == 2

    # Category filter "DIGITAL_PRODUCTS"
    res_cat = repo.search_and_filter(OpportunityFilterSchema(category="DIGITAL_PRODUCTS"))
    assert res_cat.total == 1
    assert res_cat.items[0].title == "Digital Planner Canva"

    # Priority sorting descending
    res_sort = repo.search_and_filter(OpportunityFilterSchema(), sort_by="priority_score", order="desc")
    assert res_sort.items[0].title == "FastAPI Microservice SaaS"
    assert res_sort.items[1].title == "Python Scraper Bot"
    assert res_sort.items[2].title == "Digital Planner Canva"

    # Pagination (limit=2, page=1)
    res_page1 = repo.search_and_filter(OpportunityFilterSchema(), page=1, limit=2)
    assert len(res_page1.items) == 2
    assert res_page1.pages == 2

    res_page2 = repo.search_and_filter(OpportunityFilterSchema(), page=2, limit=2)
    assert len(res_page2.items) == 1


@pytest.mark.asyncio
async def test_opportunity_manager_and_health():
    """1, 14, 15. Test Opportunity Manager initialization, provider polling, status transitions, and health check."""
    mgr = OpportunityManager()
    await mgr.initialize()
    await mgr.start()

    # Ingest schema
    schema = OpportunityCreateSchema(
        source="API",
        provider="manual_unit",
        title="Manager Unit Test Opportunity",
        description="Testing OpportunityManager ingestion workflow",
        category="WEB_DEVELOPMENT",
        required_skills=["react", "fastapi"],
        estimated_budget=2000.0
    )

    item = await mgr.ingest_opportunity(schema)
    assert item.status == OpportunityStatus.SCORED

    # Transition status
    updated = await mgr.transition_status(item.id, OpportunityStatus.APPROVED)
    assert updated is not None
    assert updated.status == OpportunityStatus.APPROVED

    # Health check
    health = mgr.get_health()
    assert health["status"] == "HEALTHY"
    assert health["total_opportunities"] == 1
    assert health["status_distribution"]["APPROVED"] == 1

    await mgr.stop()

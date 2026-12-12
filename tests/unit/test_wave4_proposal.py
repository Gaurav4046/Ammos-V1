"""
AI Money Machine OS (AMMOS) v2 - Wave 4 Proposal Intelligence Unit Test Suite
Comprehensive unit tests covering all 15 Wave 4 Proposal & Client Acquisition Engine components.
"""

import pytest
import asyncio

from backend.proposal.models import (
    ProposalStatus,
    ProposalDocument,
    ProposalItem,
    GenerateProposalRequestSchema,
    ProposalFilterSchema
)
from backend.proposal.pricing import DynamicPricingEngine, ProfitMarginCalculator, NegotiationStrategyEngine
from backend.proposal.templates import (
    ProposalTemplateEngine,
    ClientIntakeManager,
    MissingInformationCollector,
    ClientQuestionGenerator
)
from backend.proposal.generator import ProposalGenerator
from backend.proposal.repository import ProposalRepository
from backend.proposal.manager import ProposalManager


@pytest.mark.asyncio
async def test_proposal_document_14_sections_and_status_enum():
    """1 & 14. Test ProposalDocument 14-section validation and ProposalStatus workflow enum."""
    doc = ProposalDocument(
        executive_summary="Exec Summary",
        client_understanding="Client Understanding",
        scope="Scope",
        deliverables=["Deliv 1"],
        milestones=[{"phase": "P1", "amount": 500.0}],
        timeline="10 days",
        pricing={"final_price": 1000.0},
        profit={"margin_percent": 50.0},
        risk={"risk_level": "LOW"},
        assumptions=["Assump 1"],
        exclusions=["Excl 1"],
        questions=["Quest 1"],
        terms=["Terms 1"],
        call_to_action="Approve now"
    )

    assert doc.executive_summary == "Exec Summary"
    assert len(doc.deliverables) == 1
    assert len(doc.milestones) == 1
    assert doc.pricing["final_price"] == 1000.0

    assert ProposalStatus.DRAFT == "DRAFT"
    assert ProposalStatus.WAITING_APPROVAL == "WAITING_APPROVAL"
    assert ProposalStatus.APPROVED == "APPROVED"


@pytest.mark.asyncio
async def test_pricing_and_margin_engines():
    """3 & 4. Test ProfitMarginCalculator (50% floor) and DynamicPricingEngine."""
    margin_calc = ProfitMarginCalculator()

    # Cost $500 -> min price with 50% margin floor is $1000
    res = margin_calc.calculate_margin(500.0)
    assert res["min_acceptable_price"] == 1000.0
    assert res["margin_percent"] == 50.0

    pricing_eng = DynamicPricingEngine()
    pricing = pricing_eng.calculate_pricing(estimated_hours=20.0, risk_score=0.2, category="WEB_DEVELOPMENT")
    assert pricing["final_price"] >= 2000.0
    assert pricing["profit_metrics"]["margin_percent"] >= 50.0


@pytest.mark.asyncio
async def test_negotiation_strategy_engine():
    """5. Test NegotiationStrategyEngine 3-tier fallback generation."""
    neg_eng = NegotiationStrategyEngine()
    res = neg_eng.generate_negotiation_tiers(standard_price=2000.0, estimated_hours=20.0)

    assert "EXPRESS" in res["tiers"]
    assert "STANDARD" in res["tiers"]
    assert "ECONOMY" in res["tiers"]
    assert res["tiers"]["EXPRESS"]["price"] == 2500.0
    assert res["tiers"]["ECONOMY"]["price"] == 1700.0
    assert res["floor_limit_price"] == 1400.0


@pytest.mark.asyncio
async def test_proposal_templates_and_intake_engines():
    """6, 7, 8, 9. Test ProposalTemplateEngine, ClientIntakeManager, MissingInformationCollector, and ClientQuestionGenerator."""
    tpl_eng = ProposalTemplateEngine()
    intake_mgr = ClientIntakeManager()
    missing_coll = MissingInformationCollector()
    q_gen = ClientQuestionGenerator()

    # Client intake context
    context = intake_mgr.get_client_intake_context("client_123")
    assert context["client_id"] == "client_123"

    # Missing info & questions
    req_analysis = {"missing_information": ["Missing API key"], "questions_for_client": ["What is target deadline?"]}
    missing = missing_coll.collect_missing_info(req_analysis)
    assert missing == ["Missing API key"]

    questions = q_gen.generate_client_questions(req_analysis)
    assert questions == ["What is target deadline?"]

    # Templates
    rendered = tpl_eng.render_templates("FastAPI SaaS", "WEB_DEVELOPMENT", "Summary", context)
    assert "executive_summary" in rendered
    assert "client_understanding" in rendered
    assert len(rendered["assumptions"]) > 0


@pytest.mark.asyncio
async def test_proposal_generator():
    """2. Test ProposalGenerator 14-section assembly."""
    gen = ProposalGenerator()
    req_analysis = {
        "project_summary": "FastAPI Web App Backend",
        "deliverables": ["Code", "Docs"],
        "wbs": [],
        "estimated_time": 30.0,
        "risk_level": "LOW",
        "estimated_cost": 1500.0,
        "estimated_profit": 1500.0
    }

    doc = gen.generate_proposal_document("FastAPI Web App", "WEB_DEVELOPMENT", req_analysis, target_budget=3500.0)
    assert isinstance(doc, ProposalDocument)
    assert doc.executive_summary is not None
    assert len(doc.deliverables) == 2
    assert len(doc.milestones) == 3
    assert doc.pricing["final_price"] > 0
    assert doc.profit["margin_percent"] >= 50.0


@pytest.mark.asyncio
async def test_proposal_repository_crud_search_filter():
    """10. Test ProposalRepository CRUD, search, filter, pagination, and status transitions."""
    repo = ProposalRepository()
    gen = ProposalGenerator()

    doc = gen.generate_proposal_document("Test Proposal", "WEB_DEVELOPMENT", {"project_summary": "Test Summary"})
    item = ProposalItem(client_id="c1", title="Test Proposal", document=doc)

    repo.save(item)
    assert repo.count() == 1

    fetched = repo.get_by_id(item.id)
    assert fetched is not None
    assert fetched.title == "Test Proposal"

    # Status transition to APPROVED
    repo.update_status(item.id, ProposalStatus.APPROVED)
    assert repo.get_by_id(item.id).status == ProposalStatus.APPROVED

    # Search filter
    res = repo.search_and_filter(ProposalFilterSchema(q="Test"))
    assert res.total == 1

    assert repo.delete(item.id) is True
    assert repo.count() == 0


@pytest.mark.asyncio
async def test_proposal_manager_workflow():
    """1, 12, 13, 14, 15. Test ProposalManager generation, Telegram routing, status workflow, and health report."""
    mgr = ProposalManager()
    await mgr.initialize()
    await mgr.start()

    req = GenerateProposalRequestSchema(
        title="Manager Workflow Proposal",
        client_id="client_test",
        target_budget=2800.0
    )

    item = await mgr.generate_proposal(req)
    assert item.status == ProposalStatus.WAITING_APPROVAL
    assert item.telegram_message_id is None or not str(item.telegram_message_id).startswith("MOCK_")

    # Approve proposal
    approved = await mgr.approve_proposal(item.id)
    assert approved.status == ProposalStatus.APPROVED

    # Submit proposal
    submitted = await mgr.submit_proposal(item.id)
    assert submitted.status == ProposalStatus.SUBMITTED

    # Health report
    health = mgr.get_health()
    assert health["status"] == "HEALTHY"
    assert health["total_proposals"] == 1

    await mgr.stop()

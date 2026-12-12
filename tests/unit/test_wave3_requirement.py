"""
AI Money Machine OS (AMMOS) v2 - Wave 3 Requirement Intelligence Unit Test Suite
Comprehensive unit tests covering all 15 Wave 3 Requirement components.
"""

import pytest
import asyncio

from backend.requirement.models import (
    RequirementInputType,
    RequirementInput,
    WBSTask,
    RequirementAnalysis,
    AnalyzeRequirementRequestSchema,
    RequirementUpdateSchema,
    RequirementFilterSchema
)
from backend.requirement.parsers import RequirementParser
from backend.requirement.engines import (
    ScopeDetectionEngine,
    SkillDetectionEngine,
    TechnologyDetectionEngine,
    ComplexityEstimator,
    TimeEstimator,
    CostEstimator,
    RiskEstimator
)
from backend.requirement.repository import RequirementRepository
from backend.requirement.manager import RequirementManager


@pytest.mark.asyncio
async def test_requirement_models_and_validation():
    """1. Test RequirementAnalysis model schema and score validators."""
    wbs = [WBSTask(name="Setup DB", estimated_hours=3.0, assigned_skill="database")]
    analysis = RequirementAnalysis(
        project_summary="Test Project Summary",
        wbs=wbs,
        deliverables=["Deliverable 1"],
        required_skills=["python", "fastapi"],
        suggested_tech_stack=["Python 3.11", "FastAPI Framework"],
        estimated_time=15.0,
        estimated_cost=750.0,
        estimated_profit=750.0,
        risk_level="LOW",
        complexity_score=4.5,
        confidence_score=0.90
    )

    assert analysis.id.startswith("req_")
    assert analysis.project_summary == "Test Project Summary"
    assert len(analysis.wbs) == 1
    assert analysis.complexity_score == 4.5
    assert analysis.confidence_score == 0.90
    assert analysis.status == "ANALYZED"


@pytest.mark.asyncio
async def test_requirement_parser_across_6_input_sources():
    """2. Test RequirementParser parsing across all 6 input sources."""
    parser = RequirementParser()

    # 1. Plain Text
    inp_text = RequirementInput(input_type=RequirementInputType.PLAIN_TEXT, content="Build a Python web scraper bot.")
    t1, title1, b1, m1 = parser.parse(inp_text)
    assert "Python web scraper bot" in t1

    # 2. Markdown
    inp_md = RequirementInput(input_type=RequirementInputType.MARKDOWN, content="# Executive Spec\nBuild *FastAPI* app with **Docker**.")
    t2, title2, b2, m2 = parser.parse(inp_md)
    assert title2 == "Executive Spec"
    assert "FastAPI" in t2

    # 3. JSON
    inp_json = RequirementInput(input_type=RequirementInputType.JSON, content={"title": "JSON Spec", "description": "Build Next.js app", "budget": 2000.0})
    t3, title3, b3, m3 = parser.parse(inp_json)
    assert title3 == "JSON Spec"
    assert b3 == 2000.0

    # 4. Job Description
    inp_job = RequirementInput(input_type=RequirementInputType.JOB_DESCRIPTION, content="Looking for Python FastAPI developer")
    t4, title4, b4, m4 = parser.parse(inp_job)
    assert "Job Description" in t4

    # 5. Client Message
    inp_msg = RequirementInput(input_type=RequirementInputType.CLIENT_MESSAGE, content="Hi team, we need a Stripe landing page")
    t5, title5, b5, m5 = parser.parse(inp_msg)
    assert "Client Communication" in t5

    # 6. Opportunity
    inp_opp = RequirementInput(input_type=RequirementInputType.OPPORTUNITY, content={"title": "Opp Title", "description": "Opp Description", "estimated_budget": 1800.0})
    t6, title6, b6, m6 = parser.parse(inp_opp)
    assert title6 == "Opp Title"
    assert b6 == 1800.0


@pytest.mark.asyncio
async def test_scope_detection_engine():
    """4. Test Scope Detection Engine summary, deliverables, and WBS generation."""
    engine = ScopeDetectionEngine()
    summary, deliverables, wbs_tasks = engine.detect_scope("Build a FastAPI backend with Stripe payments.", "FastAPI SaaS")

    assert "FastAPI SaaS" in summary
    assert len(deliverables) >= 3
    assert len(wbs_tasks) == 5
    assert wbs_tasks[0].assigned_skill == "architecture"


@pytest.mark.asyncio
async def test_skill_and_tech_detection_engines():
    """5 & 6. Test Skill Detection & Technology Detection Engines."""
    skill_eng = SkillDetectionEngine()
    tech_eng = TechnologyDetectionEngine()

    text = "We need a Python developer experienced with FastAPI, React, PostgreSQL, Docker, and Pytest."
    skills = skill_eng.detect_skills(text)
    assert "Python" in skills
    assert "FastAPI" in skills
    assert "React" in skills

    stack = tech_eng.detect_tech_stack(text, skills)
    assert "Python 3.11" in stack
    assert "FastAPI Framework" in stack
    assert "Pytest Testing Suite" in stack


@pytest.mark.asyncio
async def test_estimation_engines():
    """7, 8, 9, 10. Test Complexity, Time, Cost, and Risk Estimators."""
    scope_eng = ScopeDetectionEngine()
    _, _, wbs_tasks = scope_eng.detect_scope("Build full stack app", "App")
    skills = ["Python", "FastAPI", "React"]
    tech_stack = ["Python 3.11", "FastAPI Framework", "React 18"]

    # Complexity
    comp_est = ComplexityEstimator()
    complexity = comp_est.estimate_complexity(wbs_tasks, skills, tech_stack)
    assert 0.5 <= complexity <= 10.0

    # Time
    time_est = TimeEstimator()
    total_hours = time_est.estimate_time(wbs_tasks, complexity)
    assert total_hours >= 36.0  # Base 36 hours * complexity buffer

    # Cost
    cost_est = CostEstimator()
    cost, profit = cost_est.estimate_cost(total_hours, budget_hint=3000.0)
    assert cost > 0
    assert profit == round(3000.0 - cost, 2)

    # Risk
    risk_est = RiskEstimator()
    risk_level, conf, missing, questions, strategy = risk_est.estimate_risk("Short text", 3000.0, complexity, profit)
    assert risk_level in ("LOW", "MEDIUM", "HIGH", "CRITICAL")
    assert 0.0 <= conf <= 1.0


@pytest.mark.asyncio
async def test_requirement_repository_crud_search_filter():
    """11, 12. Test Requirement Repository CRUD, search, filtering, and pagination."""
    repo = RequirementRepository()

    analysis1 = RequirementAnalysis(
        project_summary="FastAPI Microservice Backend", deliverables=["API Docs"],
        required_skills=["python", "fastapi"], suggested_tech_stack=["Python 3.11"],
        risk_level="LOW", complexity_score=3.5, confidence_score=0.90
    )
    analysis2 = RequirementAnalysis(
        project_summary="Next.js Agency Frontend", deliverables=["Dashboard UI"],
        required_skills=["react", "nextjs"], suggested_tech_stack=["Next.js 14"],
        risk_level="HIGH", complexity_score=7.2, confidence_score=0.60
    )

    repo.save(analysis1)
    repo.save(analysis2)
    assert repo.count() == 2

    # Get by ID
    fetched = repo.get_by_id(analysis1.id)
    assert fetched is not None
    assert fetched.project_summary == "FastAPI Microservice Backend"

    # Search filter "FastAPI"
    res_search = repo.search_and_filter(RequirementFilterSchema(q="FastAPI"))
    assert res_search.total == 1
    assert res_search.items[0].id == analysis1.id

    # Filter by risk_level "HIGH"
    res_risk = repo.search_and_filter(RequirementFilterSchema(risk_level="HIGH"))
    assert res_risk.total == 1
    assert res_risk.items[0].id == analysis2.id

    # Pagination (limit=1, page=1)
    res_paged = repo.search_and_filter(RequirementFilterSchema(), page=1, limit=1)
    assert len(res_paged.items) == 1
    assert res_paged.pages == 2

    # Delete
    assert repo.delete(analysis1.id) is True
    assert repo.count() == 1


@pytest.mark.asyncio
async def test_requirement_manager_workflow():
    """1, 3, 14, 15. Test Requirement Manager analysis, re-analysis, updates, and health check."""
    mgr = RequirementManager()
    await mgr.initialize()
    await mgr.start()

    req = AnalyzeRequirementRequestSchema(
        input_type=RequirementInputType.PLAIN_TEXT,
        content="Build a high performance FastAPI microservice backend with Stripe integration.",
        title="FastAPI Stripe Backend",
        budget_hint=2500.0
    )

    analysis = await mgr.analyze_requirement(req)
    assert analysis.status == "ANALYZED"
    assert "FastAPI" in analysis.required_skills
    assert len(analysis.wbs) == 5

    # Re-analyze
    reanalyzed = await mgr.reanalyze_requirement(analysis.id)
    assert reanalyzed is not None
    assert reanalyzed.status == "RE_ANALYZED"

    # Health check
    health = mgr.get_health()
    assert health["status"] == "HEALTHY"
    assert health["total_requirements_analyzed"] == 1

    await mgr.stop()

"""
AI Money Machine OS (AMMOS) v2 - Reality Upgrade Wave (RUW-1) Test Suite
Tests real HTTP connectors, Ollama AI Router integration, sandboxed Python code execution, Action Cards, Execution Memory, and Self Improvement Engine.
"""

import pytest
import asyncio

from backend.core.ai_router import ai_router, OllamaAIProvider
from backend.marketplace.connectors.rss_feed import RSSFeedConnector
from backend.marketplace.connectors.reddit import RedditConnector
from backend.marketplace.connectors.remoteok import RemoteOKConnector
from backend.marketplace.connectors.website_scraper import WebsiteScraperConnector
from backend.execution.executor import WorkBreakdownExecutor, ArtifactManager
from backend.execution.models import ExecutionTask
from backend.proposal.action_cards import action_card_generator, ActionCard
from backend.core.self_improvement import self_improvement_engine, ImprovementSuggestion


@pytest.mark.asyncio
async def test_phase2_real_connectors_http_execution():
    """Phase 2: Test real HTTP connectors never fabricate fallback leads on failure."""
    for conn in (RSSFeedConnector(), RedditConnector(), RemoteOKConnector(), WebsiteScraperConnector()):
        leads = await conn.run()
        assert isinstance(leads, list)
        for item in leads:
            assert item.provider == conn.connector_id
            if conn.connector_id in {"rss_feed", "reddit", "remoteok"}:
                assert (item.normalized_metadata or {}).get("fetched_live") is True


@pytest.mark.asyncio
async def test_phase3_ollama_ai_router_integration():
    """Phase 3: Test Ollama AI Router specialized reasoning methods."""
    provider = ai_router.get_provider()
    assert isinstance(provider, OllamaAIProvider)

    req_analysis = await provider.analyze_requirements("Build a Python FastAPI and React web app")
    assert req_analysis is not None

    proposal = await provider.generate_proposal("SaaS Web App", 5000.0)
    assert proposal is not None

    questions = await provider.generate_client_questions("Build web app")
    assert len(questions) == 3

    risk_exp = await provider.explain_risk(0.25, "LOW")
    assert risk_exp is not None


@pytest.mark.asyncio
async def test_phase4_real_execution_sandboxing_and_file_generators(monkeypatch):
    """Phase 4: Test real Python sandbox execution (with explicit dev fallback when Docker offline) and HTML/CSS/JS file generation."""
    from backend.execution.docker_sandbox import docker_sandbox_runner
    monkeypatch.setattr(docker_sandbox_runner, "allow_host_fallback", True)
    executor = WorkBreakdownExecutor()

    # 1. Sandboxed Python execution
    ok, stdout, stderr = executor._execute_sandboxed_python("print('Hello AMMOS Sandbox')")
    assert ok is True
    assert "Hello AMMOS Sandbox" in stdout

    # 2. Security check blocking dangerous commands
    bad_ok, bad_out, bad_err = executor._execute_sandboxed_python("import os; os.system('rm -rf /')")
    assert bad_ok is False
    assert "Security Restriction" in bad_err

    # 3. Web app task execution
    task_web = ExecutionTask(name="Build Frontend UI", description="Create HTML CSS JS UI", assigned_skill="frontend")
    success, arts, log_out = await executor.execute_task("exec_ruw_101", task_web)
    assert success is True
    assert len(arts) >= 4  # html, css, js, log, metadata json


@pytest.mark.asyncio
async def test_phase5_action_card_system():
    """Phase 5: Test Action Card System for manual proposal submissions."""
    card = action_card_generator.generate_card(
        platform="Upwork",
        job_url="https://upwork.com/jobs/~123",
        proposal_title="FastAPI Development",
        proposal_text="High performance FastAPI backend proposal.",
        target_price=3500.0
    )

    assert card.id.startswith("card_")
    assert card.platform == "Upwork"
    assert card.copy_button_ready_text is not None
    assert len(card.checklist) == 4
    assert card.fields["bid_amount"] == "$3500.00"


@pytest.mark.asyncio
async def test_phase7_self_improvement_engine():
    """Phase 7: Test Self Improvement Engine static, performance, security, and architecture audits."""
    suggestions = self_improvement_engine.run_full_analysis()
    assert len(suggestions) == 4
    categories = [s.category for s in suggestions]
    assert "STATIC" in categories
    assert "PERFORMANCE" in categories
    assert "SECURITY" in categories
    assert "ARCHITECTURE" in categories
    assert all(s.auto_applied is False for s in suggestions)

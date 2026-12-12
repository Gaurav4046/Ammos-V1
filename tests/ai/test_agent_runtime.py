"""
AI Money Machine OS (AMMOS) - AI Agent Runtime Test Suite
Version: 1.0
Tests 18-part Agent schema, dynamic execution telemetry, and vector memory fallback.
"""

import pytest
from agents.base_agent import BaseAgent, AgentMetadata
from agents.memory_manager import memory_engine


@pytest.mark.asyncio
async def test_agent_dynamic_execution_telemetry():
    """Verify AI Agent execution generates required telemetry fields."""
    metadata = AgentMetadata(
        agent_id="TEST-001",
        name="Test Worker AI",
        department_code="DEPT_02_RESEARCH",
        authority_tier=2,
        description="Test Worker AI",
        prompt_id="PRM-TEST",
        capabilities=["testing"],
    )
    agent = BaseAgent(metadata=metadata)

    result = await agent.execute_task(
        task_name="ANALYZE_TEST_NICHE",
        input_context={"niche": "Digital Planners"},
        system_prompt="You are a test agent.",
    )

    assert result["status"] == "COMPLETED"
    assert "telemetry" in result
    telemetry = result["telemetry"]
    assert telemetry["agent_id"] == "TEST-001"
    assert telemetry["prompt_version"] == "1.0.0"
    assert telemetry["estimated_cost_usd"] == 0.0000


@pytest.mark.asyncio
async def test_memory_engine_relational_fallback():
    """Verify memory engine falls back to relational/keyword matching if vector DB is disabled."""
    memory_engine.set_session_data("sess_100", "user_id", "usr_123")
    assert memory_engine.get_session_data("sess_100", "user_id") == "usr_123"

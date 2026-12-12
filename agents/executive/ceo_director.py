"""
Department 01 — Executive Department Director AI Agent (CEO Director AI)
Authority Tier: Tier 5 (Global Executive Control)
"""

from agents.base_agent import BaseAgent, AgentMetadata


def create_ceo_director_agent() -> BaseAgent:
    """Instantiate Executive Director AI Agent (Tier 5 Authority)."""
    metadata = AgentMetadata(
        agent_id="EX-001",
        name="CEO Director AI",
        department_code="DEPT_01_EXECUTIVE",
        authority_tier=5,
        prompt_id="system/master_system_prompt.md",
        description="Global Executive Director overseeing enterprise business strategy, approvals, and AI workforce performance.",
        capabilities=["global_approval", "strategy_override", "kpi_monitoring", "agent_escalation"],
    )
    return BaseAgent(metadata=metadata)

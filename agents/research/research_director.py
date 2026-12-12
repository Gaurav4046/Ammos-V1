"""
Department 02 — Research Department Director AI Agent
Authority Tier: Tier 4 (Department Director Authority)
"""

from agents.base_agent import BaseAgent, AgentMetadata


def create_research_director_agent() -> BaseAgent:
    """Instantiate Research Director AI Agent (Tier 4 Authority)."""
    metadata = AgentMetadata(
        agent_id="RS-001",
        name="Research Director AI",
        department_code="DEPT_02_RESEARCH",
        authority_tier=4,
        prompt_id="research/market_research_prompt.md",
        description="Leads Market Research Department, niche discovery, competitor benchmarking, and Quality Score evaluation.",
        capabilities=["market_research", "competitor_analysis", "opportunity_scoring", "niche_discovery"],
    )
    return BaseAgent(metadata=metadata)

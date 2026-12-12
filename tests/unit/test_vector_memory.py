"""
AI Money Machine OS (AMMOS) v2 - Vector Memory & AI Cost Budgeting Unit Test Suite
Verifies 1536-dim vector memory insertion, semantic search, cosine similarity ranking,
budget limit enforcement, cost accounting, and existing memory regressions.
"""

import pytest
from backend.core.memory_layer import memory_layer
from backend.core.vector_memory import (
    VectorMemoryStore,
    AICostBudgetManager,
    AICostCalculator,
    cosine_similarity,
    generate_fallback_text_embedding
)


@pytest.fixture(autouse=True)
def setup_test_memory():
    """Reset memory states before each test execution."""
    memory_layer.working_memory.cleanup_expired()
    memory_layer.working_memory._store.clear()
    memory_layer.working_memory._locks.clear()
    memory_layer.long_term_memory._persistent_store.clear()
    memory_layer.vector_memory.clear()


def test_cosine_similarity_mathematical_precision():
    """Verify exact mathematical cosine similarity calculations."""
    v1 = [1.0, 0.0, 0.0]
    v2 = [1.0, 0.0, 0.0]
    v3 = [0.0, 1.0, 0.0]

    assert cosine_similarity(v1, v2) == 1.0
    assert cosine_similarity(v1, v3) == 0.0
    assert cosine_similarity([], [1.0]) == 0.0


def test_fallback_text_embedding_generation():
    """Verify deterministic 1536-dim vector generation for fallback text embeddings."""
    emb1 = generate_fallback_text_embedding("React Landing Page Project")
    emb2 = generate_fallback_text_embedding("React Landing Page Project")
    emb3 = generate_fallback_text_embedding("Python FastAPI Backend Microservice")

    assert len(emb1) == 1536
    assert len(emb2) == 1536
    # Same content produces identical vectors
    assert cosine_similarity(emb1, emb2) == pytest.approx(1.0, rel=1e-4)
    # Different content produces distinct similarity score < 1.0
    sim_diff = cosine_similarity(emb1, emb3)
    assert sim_diff < 1.0


@pytest.mark.asyncio
async def test_memory_insertion_and_token_cost_calculation():
    """Verify memory insertion, token estimation, and provider token cost calculation."""
    content = "Deploying production Next.js frontend with TailwindCSS and Deep Navy theme"
    mem_item = await memory_layer.add_semantic_memory(
        content=content,
        metadata={"category": "UI_DESIGN"},
        namespace="proposals",
        provider="openai",
        model="gpt-4o"
    )

    assert mem_item.id.startswith("vec_")
    assert mem_item.content == content
    assert mem_item.namespace == "proposals"
    assert mem_item.token_count > 0
    assert mem_item.cost_usd > 0.0  # Paid provider model calculates non-zero cost
    assert len(mem_item.embedding) == 1536


@pytest.mark.asyncio
async def test_semantic_search_behavior_and_ranking():
    """Verify semantic vector search ranks relevant memories highest."""
    await memory_layer.add_semantic_memory(
        content="Enterprise E-commerce platform built with React, Next.js, and Stripe billing",
        metadata={"project": "shop_app"},
        namespace="code_solutions"
    )
    await memory_layer.add_semantic_memory(
        content="Python Automated Scraper Engine built with Playwright and BeautifulSoup",
        metadata={"project": "scraper_bot"},
        namespace="code_solutions"
    )
    await memory_layer.add_semantic_memory(
        content="DocuSign Contract Signatures integration for legal service agreements",
        metadata={"project": "legal_bot"},
        namespace="code_solutions"
    )

    # Search for Next.js/Stripe React e-commerce
    results = await memory_layer.search_semantic_memory(
        query="React Next.js E-commerce frontend with payment checkout",
        top_k=2,
        namespace="code_solutions"
    )

    assert len(results) == 2
    # Highest ranked item should be the E-commerce item
    assert "E-commerce" in results[0]["content"]
    assert results[0]["score"] > results[1]["score"]


@pytest.mark.asyncio
async def test_empty_and_no_result_search():
    """Verify empty query string and missing namespace searches return empty lists safely."""
    # Empty query string
    res_empty = await memory_layer.search_semantic_memory(query="", namespace="code_solutions")
    assert res_empty == []

    # Nonexistent namespace search
    res_no_ns = await memory_layer.search_semantic_memory(query="Database migration", namespace="nonexistent_ns")
    assert res_no_ns == []


def test_unavailable_vector_backend_fallback():
    """Verify fallback when PgVector database is unavailable reports IN_MEMORY_FALLBACK status safely."""
    health = memory_layer.get_health()
    assert health["status"] in ["HEALTHY", "UNINITIALIZED"]
    assert "IN_MEMORY_FALLBACK" in health["vector_backend_status"]
    assert "ai_cost_budget" in health


def test_ai_cost_calculation_accounting():
    """Verify provider-aware token accounting logic for different model pricing tiers."""
    # Free local Ollama
    cost_ollama = AICostCalculator.calculate_cost("ollama", "llama3", prompt_tokens=1000, completion_tokens=500)
    assert cost_ollama == 0.0

    # OpenAI GPT-4o
    cost_gpt4o = AICostCalculator.calculate_cost("openai", "gpt-4o", prompt_tokens=1000, completion_tokens=1000)
    # 1000 input tokens * 0.0025 + 1000 output tokens * 0.010 = 0.0125
    assert cost_gpt4o == 0.0125


def test_budget_limit_enforcement_and_provider_cost_tracking():
    """Verify budget limits reject operations when daily limit is exceeded."""
    budget_mgr = AICostBudgetManager(daily_limit_usd=0.05, monthly_limit_usd=1.0)

    # 1st execution within budget
    budget_mgr.record_usage("openai", "gpt-4o", prompt_tokens=1000, completion_tokens=1000)  # $0.0125
    summary = budget_mgr.get_summary()
    assert summary["daily_spent_usd"] == 0.0125

    # 2nd execution pushing total over $0.05 budget cap
    with pytest.raises(ValueError) as excinfo:
        for _ in range(5):
            budget_mgr.record_usage("openai", "gpt-4o", prompt_tokens=2000, completion_tokens=2000)  # $0.025 per call

    assert "AI Budget Exceeded" in str(excinfo.value)


def test_existing_memory_regressions():
    """Verify Working Memory, Long Term Memory, Client Memory, and Project Memory remain 100% functional."""
    # 1. Working Memory TTL & Lock
    memory_layer.working_memory.set("temp_key", "temp_val", ttl_seconds=60, namespace="test")
    assert memory_layer.working_memory.get("temp_key", namespace="test") == "temp_val"

    # 2. Long Term Memory Entity
    memory_layer.long_term_memory.save_entity("test_entity", "id_1", {"name": "Test Item"})
    loaded = memory_layer.long_term_memory.load_entity("test_entity", "id_1")
    assert loaded["name"] == "Test Item"

    # 3. Client Memory
    memory_layer.client_memory.record_client_interaction("cli_100", {"note": "Called client"})
    profile = memory_layer.client_memory.get_client_profile("cli_100")
    assert len(profile["interactions"]) == 1

    # 4. Project Memory
    memory_layer.project_memory.store_project_artifact("proj_200", "arch.png", {"size": 1024})
    artifacts = memory_layer.project_memory.get_project_artifacts("proj_200")
    assert len(artifacts) == 1

"""
AI Money Machine OS (AMMOS) v2 - AI Vector Memory & Token Cost Budgeting Engine
Provides 1536-dim Vector Memory Storage, Cosine Similarity Search, Provider-Aware Token Cost Accounting,
and Budget Limit Enforcement.
"""

from typing import Dict, Any, List, Optional, Set
import math
import hashlib
import threading
from datetime import datetime, timezone
import structlog
from pydantic import BaseModel, Field

from backend.config import settings
from backend.core.ai_router import ai_router

logger = structlog.get_logger("ammos.core.vector_memory")


class VectorMemoryItem(BaseModel):
    """Structured Vector Memory Entity."""
    id: str = Field(description="Unique Memory UUID")
    namespace: str = Field(default="default", description="Memory namespace partition")
    content: str = Field(description="Raw text content stored in memory")
    embedding: List[float] = Field(description="1536-dimensional vector embedding")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Metadata key-value pairs")
    token_count: int = Field(default=0, description="Estimated token count")
    cost_usd: float = Field(default=0.0, description="Calculated USD token cost")
    provider: str = Field(default="ollama", description="AI Model provider identifier")
    model: str = Field(default="llama3", description="AI Model identifier")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class AICostCalculator:
    """Provider-Aware Real Accounting Logic for AI Token Costs."""

    # Rates per 1,000 tokens in USD
    RATES: Dict[str, Dict[str, float]] = {
        "ollama": {"input": 0.0, "output": 0.0},  # 100% Free local AI
        "openai/gpt-4o": {"input": 0.0025, "output": 0.010},
        "openai/gpt-4o-mini": {"input": 0.00015, "output": 0.0006},
        "openai/text-embedding-3-small": {"input": 0.00002, "output": 0.0},
        "gemini/gemini-1.5-pro": {"input": 0.00125, "output": 0.005},
        "openrouter/auto": {"input": 0.0015, "output": 0.006},
        "default": {"input": 0.0015, "output": 0.006}
    }

    @classmethod
    def estimate_tokens(cls, text: str) -> int:
        """Estimate token count based on word and character length."""
        if not text:
            return 0
        words = text.split()
        return max(1, int(len(words) * 1.33))

    @classmethod
    def calculate_cost(cls, provider: str, model: str = "", prompt_tokens: int = 0, completion_tokens: int = 0) -> float:
        """Calculate exact USD cost based on provider/model token pricing rates."""
        key = f"{provider}/{model}".lower() if model else provider.lower()
        if key not in cls.RATES:
            # Check for provider prefix match (e.g. openai)
            matched = False
            for k in cls.RATES:
                if k.startswith(provider.lower() + "/") or k == provider.lower():
                    key = k
                    matched = True
                    break
            if not matched:
                key = "default"

        rates = cls.RATES[key]
        input_cost = (prompt_tokens / 1000.0) * rates["input"]
        output_cost = (completion_tokens / 1000.0) * rates["output"]
        return round(input_cost + output_cost, 6)



class AICostBudgetManager:
    """Enforces Daily and Monthly USD Budget Limits for AI Operations."""

    def __init__(self, daily_limit_usd: Optional[float] = None, monthly_limit_usd: Optional[float] = None):
        self.daily_limit_usd = daily_limit_usd or getattr(settings, "AI_DAILY_BUDGET_USD", 10.0)
        self.monthly_limit_usd = monthly_limit_usd or getattr(settings, "AI_MONTHLY_BUDGET_USD", 100.0)
        self._daily_spent_usd: float = 0.0
        self._monthly_spent_usd: float = 0.0
        self._ledger: List[Dict[str, Any]] = []
        self._lock = threading.RLock()

    def check_budget_limit(self, estimated_cost: float) -> bool:
        """Check if adding estimated_cost would breach daily or monthly budget limits."""
        with self._lock:
            if (self._daily_spent_usd + estimated_cost) > self.daily_limit_usd:
                return False
            if (self._monthly_spent_usd + estimated_cost) > self.monthly_limit_usd:
                return False
            return True

    def record_usage(
        self,
        provider: str,
        model: str,
        prompt_tokens: int,
        completion_tokens: int = 0,
        operation: str = "memory"
    ) -> Dict[str, Any]:
        """Record token usage and update accounting ledger. Raises ValueError if budget is exceeded."""
        cost = AICostCalculator.calculate_cost(provider, model, prompt_tokens, completion_tokens)
        with self._lock:
            if not self.check_budget_limit(cost):
                logger.warning(
                    "AI Cost Budget Exceeded!",
                    cost=cost,
                    daily_spent=self._daily_spent_usd,
                    daily_limit=self.daily_limit_usd
                )
                raise ValueError(
                    f"AI Budget Exceeded: Adding ${cost:.6f} breaches limit (Daily: ${self._daily_spent_usd:.4f}/${self.daily_limit_usd:.2f})"
                )

            self._daily_spent_usd = round(self._daily_spent_usd + cost, 6)
            self._monthly_spent_usd = round(self._monthly_spent_usd + cost, 6)

            entry = {
                "id": f"led_{hashlib.sha256(f'{datetime.now(timezone.utc).isoformat()}:{provider}'.encode()).hexdigest()[:12]}",
                "provider": provider,
                "model": model,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens,
                "cost_usd": cost,
                "operation": operation,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            self._ledger.append(entry)
            logger.debug("Recorded AI token cost", cost_usd=cost, operation=operation)
            return entry

    def get_summary(self) -> Dict[str, Any]:
        """Return budget summary and accounting totals."""
        with self._lock:
            return {
                "daily_spent_usd": self._daily_spent_usd,
                "daily_limit_usd": self.daily_limit_usd,
                "daily_remaining_usd": round(max(0.0, self.daily_limit_usd - self._daily_spent_usd), 4),
                "monthly_spent_usd": self._monthly_spent_usd,
                "monthly_limit_usd": self.monthly_limit_usd,
                "monthly_remaining_usd": round(max(0.0, self.monthly_limit_usd - self._monthly_spent_usd), 4),
                "total_ledger_entries": len(self._ledger)
            }

    def clear(self):
        """Reset budget tracking for test isolation."""
        with self._lock:
            self._daily_spent_usd = 0.0
            self._monthly_spent_usd = 0.0
            self._ledger.clear()


def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    """Calculate exact mathematical cosine similarity between two float vectors."""
    if not vec1 or not vec2 or len(vec1) != len(vec2):
        return 0.0

    dot_product = sum(a * b for a, b in zip(vec1, vec2))
    norm_a = math.sqrt(sum(a * a for a in vec1))
    norm_b = math.sqrt(sum(b * b for b in vec2))

    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0

    similarity = dot_product / (norm_a * norm_b)
    # Clamp float precision boundaries [-1.0, 1.0]
    return max(-1.0, min(1.0, similarity))


def generate_fallback_text_embedding(text: str, dim: int = 1536) -> List[float]:
    """
    Computes a deterministic, normalized term-frequency / character-trigram hash vector.
    Ensures genuine mathematical vector space representation when external API endpoints are offline.
    """
    if not text:
        return [0.0] * dim

    vec = [0.0] * dim
    words = text.lower().split()
    
    # Word trigrams and token hashing into 1536-dim vector space
    for word in words:
        h = int(hashlib.sha256(word.encode("utf-8")).hexdigest(), 16)
        idx = h % dim
        vec[idx] += 1.0

        # Sub-word trigram hashing
        for i in range(len(word) - 2):
            trigram = word[i:i+3]
            th = int(hashlib.md5(trigram.encode("utf-8")).hexdigest(), 16)
            tidx = th % dim
            vec[tidx] += 0.5

    norm = math.sqrt(sum(v * v for v in vec))
    if norm > 0:
        vec = [v / norm for v in vec]

    return vec


class VectorMemoryStore:
    """
    Vector Memory Storage & Semantic Search Engine.
    Supports 1536-dim embeddings, Cosine Similarity matching, and Provider Cost Budgeting.
    """

    def __init__(self, budget_manager: Optional[AICostBudgetManager] = None):
        self.budget_manager = budget_manager or AICostBudgetManager()
        self._memories: Dict[str, VectorMemoryItem] = {}
        self._lock = threading.RLock()

    async def add_memory(
        self,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
        namespace: str = "default",
        provider: str = "ollama",
        model: str = "llama3"
    ) -> VectorMemoryItem:
        """
        Store content with vector embedding into Vector Memory Store.
        Tracks token costs and enforces budget constraints.
        """
        if not content or not content.strip():
            raise ValueError("Content cannot be empty for vector memory storage.")

        tokens = AICostCalculator.estimate_tokens(content)

        # Enforce budget limit
        cost_entry = self.budget_manager.record_usage(
            provider=provider,
            model=model,
            prompt_tokens=tokens,
            operation="vector_memory_insert"
        )
        cost_usd = cost_entry["cost_usd"]

        # Generate Vector Embedding
        embedding: List[float] = []
        try:
            active_provider = ai_router.get_provider()
            embedding = await active_provider.generate_embedding(content)
        except Exception as err:
            logger.warning("AI Provider embedding call failed, using fallback vector math", error=str(err))

        # Ensure valid non-zero 1536-dim vector
        if not embedding or all(v == 0.0 for v in embedding):
            embedding = generate_fallback_text_embedding(content)

        mem_id = f"vec_{hashlib.sha256(f'{namespace}:{content}'.encode()).hexdigest()[:16]}"
        item = VectorMemoryItem(
            id=mem_id,
            namespace=namespace,
            content=content,
            embedding=embedding,
            metadata=metadata or {},
            token_count=tokens,
            cost_usd=cost_usd,
            provider=provider,
            model=model
        )

        with self._lock:
            self._memories[mem_id] = item
            logger.debug("Stored vector memory item", id=mem_id, namespace=namespace, tokens=tokens)

        return item

    async def search_semantic(
        self,
        query: str,
        top_k: int = 5,
        min_score: float = 0.0,
        namespace: str = "default"
    ) -> List[Dict[str, Any]]:
        """
        Perform Semantic Vector Search using Cosine Similarity against stored memories.
        Returns top_k items sorted by similarity score descending.
        """
        if not query or not query.strip():
            return []

        # Generate query vector embedding
        query_vec: List[float] = []
        try:
            active_provider = ai_router.get_provider()
            query_vec = await active_provider.generate_embedding(query)
        except Exception:
            pass

        if not query_vec or all(v == 0.0 for v in query_vec):
            query_vec = generate_fallback_text_embedding(query)

        with self._lock:
            candidates = [m for m in self._memories.values() if m.namespace == namespace]

        if not candidates:
            return []

        scored_results = []
        for item in candidates:
            score = cosine_similarity(query_vec, item.embedding)
            if score >= min_score:
                scored_results.append({
                    "id": item.id,
                    "content": item.content,
                    "metadata": item.metadata,
                    "score": round(score, 4),
                    "namespace": item.namespace,
                    "provider": item.provider,
                    "created_at": item.created_at
                })

        # Sort descending by similarity score
        scored_results.sort(key=lambda x: x["score"], reverse=True)
        return scored_results[:top_k]

    def clear(self):
        """Clear memory store."""
        with self._lock:
            self._memories.clear()
            self.budget_manager.clear()


# Global Singleton Vector Store Instance
vector_memory_store = VectorMemoryStore()

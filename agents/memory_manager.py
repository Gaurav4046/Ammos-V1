"""
AI Money Machine OS (AMMOS) - Enterprise Memory Architecture Engine
Version: 1.2 (3-Layer Core Memory + Optional Vector Layer)
Implements Rule 5:
- Layer 1: Session Memory (In-Memory transient request dictionary)
- Layer 2: Workflow Memory (Task execution history DAG)
- Layer 3: Business Memory (PostgreSQL database queries)
- Layer 4: Optional Vector Memory (Cos-sim semantic search, 100% optional)
"""

from typing import List, Dict, Any, Optional
import math
from backend.logging import logger


def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    """Calculate cosine similarity between two float vectors."""
    if not vec1 or not vec2:
        return 0.0
    dot = sum(a * b for a, b in zip(vec1, vec2))
    norm1 = math.sqrt(sum(a * a for a in vec1))
    norm2 = math.sqrt(sum(b * b for b in vec2))
    if norm1 == 0 or norm2 == 0:
        return 0.0
    return dot / (norm1 * norm2)


class MemoryArchitectureEngine:
    """Enterprise 3-Layer Core Memory + Optional Layer 4 Vector Search."""

    def __init__(self, is_vector_enabled: bool = False):
        self.session_memory: Dict[str, Dict[str, Any]] = {}
        self.workflow_memory: Dict[str, List[Dict[str, Any]]] = {}
        self.is_vector_enabled = is_vector_enabled
        self.vector_store: List[Dict[str, Any]] = []

    # --- LAYER 1: SESSION MEMORY ---
    def set_session_data(self, session_id: str, key: str, value: Any) -> None:
        if session_id not in self.session_memory:
            self.session_memory[session_id] = {}
        self.session_memory[session_id][key] = value

    def get_session_data(self, session_id: str, key: str, default: Any = None) -> Any:
        return self.session_memory.get(session_id, {}).get(key, default)

    # --- LAYER 2: WORKFLOW MEMORY ---
    def append_workflow_task_result(self, workflow_id: str, task_result: Dict[str, Any]) -> None:
        if workflow_id not in self.workflow_memory:
            self.workflow_memory[workflow_id] = []
        self.workflow_memory[workflow_id].append(task_result)

    def get_workflow_history(self, workflow_id: str) -> List[Dict[str, Any]]:
        return self.workflow_memory.get(workflow_id, [])

    # --- LAYER 3: BUSINESS MEMORY (PostgreSQL Relational Fallback) ---
    async def get_business_memory_record(self, db_session, model_class, record_id) -> Optional[Any]:
        """Fetch business memory record directly from PostgreSQL database."""
        return await db_session.get(model_class, record_id)

    # --- LAYER 4: OPTIONAL VECTOR MEMORY ---
    async def add_vector_memory(self, content: str, embedding: Optional[List[float]] = None) -> None:
        if self.is_vector_enabled and embedding:
            self.vector_store.append({"content": content, "embedding": embedding})

    async def search_vector_memory(self, query_embedding: List[float], top_k: int = 3) -> List[str]:
        if not self.is_vector_enabled or not self.vector_store or not query_embedding:
            return []

        scored = []
        for item in self.vector_store:
            score = cosine_similarity(query_embedding, item["embedding"])
            scored.append((score, item["content"]))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [content for score, content in scored[:top_k]]


# Global Memory Architecture Singleton (Vector Memory OFF by default for 100% relational stability)
memory_engine = MemoryArchitectureEngine(is_vector_enabled=False)

"""
AI Money Machine OS (AMMOS) v2 - Wave 1 Memory Layer
Provides Working Memory, Long-Term Memory, and Business/Client/Project Memory interfaces.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from datetime import datetime, timezone
import time
import structlog

from backend.core.module_lifecycle import IModuleLifecycle
from backend.core.config_v2 import wave1_settings

from backend.core.vector_memory import vector_memory_store, VectorMemoryStore, VectorMemoryItem

logger = structlog.get_logger("ammos.memory")



class WorkingMemoryItem:
    """Represents a key-value item in Working Memory with TTL expiration."""

    def __init__(self, key: str, value: Any, ttl_seconds: int = wave1_settings.WORKING_MEMORY_TTL_SECONDS, namespace: str = "default"):
        self.key = key
        self.value = value
        self.namespace = namespace
        self.created_at = time.time()
        self.expires_at = self.created_at + ttl_seconds if ttl_seconds > 0 else None

    def is_expired(self) -> bool:
        if self.expires_at is None:
            return False
        return time.time() > self.expires_at


class WorkingMemory:
    """In-memory active job execution context store supporting TTLs, namespaces, and tags."""

    def __init__(self):
        self._store: Dict[str, Dict[str, WorkingMemoryItem]] = {}
        self._locks: Dict[str, bool] = {}

    def set(self, key: str, value: Any, ttl_seconds: int = wave1_settings.WORKING_MEMORY_TTL_SECONDS, namespace: str = "default") -> None:
        """Set a key-value pair in working memory."""
        if namespace not in self._store:
            self._store[namespace] = {}
        self._store[namespace][key] = WorkingMemoryItem(key, value, ttl_seconds, namespace)
        logger.debug("Set working memory key", namespace=namespace, key=key)

    def get(self, key: str, default: Any = None, namespace: str = "default") -> Any:
        """Retrieve a value from working memory, purging if expired."""
        if namespace not in self._store or key not in self._store[namespace]:
            return default

        item = self._store[namespace][key]
        if item.is_expired():
            del self._store[namespace][key]
            logger.debug("Working memory key expired", namespace=namespace, key=key)
            return default

        return item.value

    def delete(self, key: str, namespace: str = "default") -> bool:
        """Delete a key from working memory."""
        if namespace in self._store and key in self._store[namespace]:
            del self._store[namespace][key]
            return True
        return False

    def clear_namespace(self, namespace: str = "default") -> int:
        """Clear all keys in a namespace."""
        if namespace in self._store:
            count = len(self._store[namespace])
            del self._store[namespace]
            return count
        return 0

    def acquire_lock(self, lock_name: str, timeout_seconds: float = 5.0) -> bool:
        """Acquire an atomic lock on a working memory key."""
        if self._locks.get(lock_name, False):
            return False
        self._locks[lock_name] = True
        return True

    def release_lock(self, lock_name: str) -> None:
        """Release an atomic lock."""
        self._locks[lock_name] = False

    def cleanup_expired(self) -> int:
        """Clean up expired keys across all namespaces."""
        expired_count = 0
        for ns in list(self._store.keys()):
            for key in list(self._store[ns].keys()):
                if self._store[ns][key].is_expired():
                    del self._store[ns][key]
                    expired_count += 1
        return expired_count


class LongTermMemory:
    """Persistent state storage manager backing structured agency entities."""

    def __init__(self):
        self._persistent_store: Dict[str, Any] = {}

    def save_entity(self, entity_type: str, entity_id: str, data: Dict[str, Any]) -> None:
        """Save a structured entity to long-term memory."""
        storage_key = f"{entity_type}:{entity_id}"
        data["updated_at"] = datetime.now(timezone.utc).isoformat()
        self._persistent_store[storage_key] = data
        logger.debug("Saved long term entity", entity_type=entity_type, entity_id=entity_id)

    def load_entity(self, entity_type: str, entity_id: str) -> Optional[Dict[str, Any]]:
        """Load a structured entity from long-term memory."""
        storage_key = f"{entity_type}:{entity_id}"
        return self._persistent_store.get(storage_key)

    def query_entities(self, entity_type: str, filter_fn: Optional[Any] = None) -> List[Dict[str, Any]]:
        """Query persistent entities matching filter criteria."""
        prefix = f"{entity_type}:"
        results = []
        for key, value in self._persistent_store.items():
            if key.startswith(prefix):
                if filter_fn is None or filter_fn(value):
                    results.append(value)
        return results


# Domain Specific Memory Interfaces

class IBusinessMemory(ABC):
    """Interface for Business Memory storing agency pricing rules, risk multipliers, and metrics."""
    @abstractmethod
    def set_pricing_rule(self, category: str, rule_data: Dict[str, Any]) -> None: pass
    @abstractmethod
    def get_pricing_rule(self, category: str) -> Optional[Dict[str, Any]]: pass


class IClientMemory(ABC):
    """Interface for Client Memory storing client interaction history and profiles."""
    @abstractmethod
    def record_client_interaction(self, client_id: str, interaction: Dict[str, Any]) -> None: pass
    @abstractmethod
    def get_client_profile(self, client_id: str) -> Optional[Dict[str, Any]]: pass


class IProjectMemory(ABC):
    """Interface for Project Memory storing project scope, execution logs, and artifacts."""
    @abstractmethod
    def store_project_artifact(self, project_id: str, artifact_name: str, artifact_meta: Dict[str, Any]) -> None: pass
    @abstractmethod
    def get_project_artifacts(self, project_id: str) -> List[Dict[str, Any]]: pass


class BusinessMemory(IBusinessMemory):
    def __init__(self, long_term: LongTermMemory):
        self._lt = long_term

    def set_pricing_rule(self, category: str, rule_data: Dict[str, Any]) -> None:
        self._lt.save_entity("business_pricing", category, rule_data)

    def get_pricing_rule(self, category: str) -> Optional[Dict[str, Any]]:
        return self._lt.load_entity("business_pricing", category)


class ClientMemory(IClientMemory):
    def __init__(self, long_term: LongTermMemory):
        self._lt = long_term

    def record_client_interaction(self, client_id: str, interaction: Dict[str, Any]) -> None:
        profile = self.get_client_profile(client_id) or {"client_id": client_id, "interactions": []}
        profile["interactions"].append(interaction)
        self._lt.save_entity("client_profile", client_id, profile)

    def get_client_profile(self, client_id: str) -> Optional[Dict[str, Any]]:
        return self._lt.load_entity("client_profile", client_id)


class ProjectMemory(IProjectMemory):
    def __init__(self, long_term: LongTermMemory):
        self._lt = long_term

    def store_project_artifact(self, project_id: str, artifact_name: str, artifact_meta: Dict[str, Any]) -> None:
        proj = self._lt.load_entity("project", project_id) or {"project_id": project_id, "artifacts": {}}
        proj["artifacts"][artifact_name] = artifact_meta
        self._lt.save_entity("project", project_id, proj)

    def get_project_artifacts(self, project_id: str) -> List[Dict[str, Any]]:
        proj = self._lt.load_entity("project", project_id)
        if not proj or "artifacts" not in proj:
            return []
        return list(proj["artifacts"].values())


class MemoryLayerManager(IModuleLifecycle):
    """Orchestrates Working, Long-Term, Business, Client, Project, and Vector Memory components."""

    def __init__(self):
        self.working_memory = WorkingMemory()
        self.long_term_memory = LongTermMemory()
        self.business_memory = BusinessMemory(self.long_term_memory)
        self.client_memory = ClientMemory(self.long_term_memory)
        self.project_memory = ProjectMemory(self.long_term_memory)
        self.vector_memory = vector_memory_store
        self._initialized = False

    @property
    def module_name(self) -> str:
        return "MemoryLayerManager"

    async def initialize(self) -> None:
        self._initialized = True
        logger.info("MemoryLayerManager initialized with Vector Memory Support")

    async def start(self) -> None:
        logger.info("MemoryLayerManager active")

    async def stop(self) -> None:
        self.working_memory.cleanup_expired()
        self.working_memory._store.clear()
        self.working_memory._locks.clear()
        self.long_term_memory._persistent_store.clear()
        self.vector_memory.clear()
        logger.info("MemoryLayerManager stopped")

    async def add_semantic_memory(
        self,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
        namespace: str = "default",
        provider: str = "ollama",
        model: str = "llama3"
    ) -> VectorMemoryItem:
        """Add document or snippet to Vector Memory Store."""
        return await self.vector_memory.add_memory(
            content=content,
            metadata=metadata,
            namespace=namespace,
            provider=provider,
            model=model
        )


    async def search_semantic_memory(
        self,
        query: str,
        top_k: int = 5,
        min_score: float = 0.0,
        namespace: str = "default"
    ) -> List[Dict[str, Any]]:
        """Perform semantic vector similarity search across memories."""
        return await self.vector_memory.search_semantic(
            query=query,
            top_k=top_k,
            min_score=min_score,
            namespace=namespace
        )

    def get_health(self) -> Dict[str, Any]:
        expired = self.working_memory.cleanup_expired()
        total_items = sum(len(ns) for ns in self.working_memory._store.values())
        return {
            "status": "HEALTHY" if self._initialized else "UNINITIALIZED",
            "working_memory_items_count": total_items,
            "expired_keys_cleaned": expired,
            "long_term_entities_count": len(self.long_term_memory._persistent_store),
            "vector_memories_count": len(self.vector_memory._memories),
            "vector_backend_status": "IN_MEMORY_FALLBACK (PgVector migration 00022 ready)",
            "ai_cost_budget": self.vector_memory.budget_manager.get_summary()
        }


# Global MemoryLayerManager Singleton
memory_layer = MemoryLayerManager()


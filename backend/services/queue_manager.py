"""
AI Money Machine OS (AMMOS) - Native Queue Manager (Redis-Backed + In-Memory Fallback)
Manages 7 Queues (Q1..Q7), idempotent deduplication, retries, dead-letter queue routing, and workflow state.
"""

import uuid
import json
import asyncio
from typing import Dict, Any, Optional, Set
from datetime import datetime, timezone
import redis.asyncio as aioredis

from backend.config import settings
from backend.constants import QueueCategory
from backend.logging import logger, get_correlation_id


class TaskEnvelope(dict):
    """Standardized Task Envelope for Queue Workers."""
    pass


class NativeQueueManager:
    """7-Queue Manager using real Redis lists/hashes with automatic fallback when Redis is unreachable."""

    MAX_RETRIES = 3

    def __init__(self, redis_url: Optional[str] = None):
        self.redis_url = redis_url or settings.REDIS_URL
        self._redis: Optional[aioredis.Redis] = None
        self._redis_loop: Optional[asyncio.AbstractEventLoop] = None
        self._redis_lock: Optional[asyncio.Lock] = None
        self._redis_checked: bool = False
        self._redis_available: bool = False
        self._in_memory_queues: Dict[str, asyncio.Queue] = {
            q.value: asyncio.Queue() for q in QueueCategory
        }
        self._idempotency_keys: Set[str] = set()
        self._workflow_states: Dict[str, Dict[str, Any]] = {}

    async def _get_redis(self) -> Optional[aioredis.Redis]:
        loop = asyncio.get_running_loop()
        if self._redis_loop is not loop:
            # Event loop changed (e.g. across asyncio.run() invocations); discard old loop's pool safely
            self._redis = None
            self._redis_loop = loop
            self._redis_lock = asyncio.Lock()
            self._redis_checked = False
            self._redis_available = False

        if self._redis_checked:
            return self._redis if self._redis_available else None

        if self._redis_lock is None:
            self._redis_lock = asyncio.Lock()

        async with self._redis_lock:
            if self._redis_checked:
                return self._redis if self._redis_available else None
            is_loopback = any(h in (self.redis_url or "").lower() for h in ("localhost", "127.0.0.1", "::1"))
            connect_timeout = 0.05 if is_loopback else 0.5
            try:
                if self._redis is None:
                    self._redis = aioredis.from_url(
                        self.redis_url,
                        decode_responses=True,
                        socket_connect_timeout=connect_timeout,
                        socket_timeout=0.25 if is_loopback else 1.0,
                        max_connections=getattr(settings, "REDIS_MAX_CONNECTIONS", 50),
                    )
                await self._redis.ping()
                self._redis_checked = True
                self._redis_available = True
                return self._redis
            except Exception as exc:
                self._redis = None
                if not self._redis_checked:
                    logger.warning("Redis unavailable; falling back to local asyncio queues", error=str(exc))
                self._redis_checked = True
                self._redis_available = False
                return None

    async def reset_connection_probe(self) -> bool:
        """Re-probe Redis connectivity explicitly."""
        self._redis_checked = False
        r = await self._get_redis()
        return r is not None

    async def acquire_idempotency_lock(self, key: str, ttl_seconds: int = 86400) -> bool:
        """Prevent duplicate execution for the same workflow/task key."""
        r = await self._get_redis()
        if r is not None:
            acquired = await r.set(f"ammos:idemp:{key}", "1", nx=True, ex=ttl_seconds)
            return bool(acquired)
        if key in self._idempotency_keys:
            return False
        self._idempotency_keys.add(key)
        return True

    async def set_workflow_state(self, workflow_id: str, state: str, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Persist workflow lifecycle transition state in Redis or local store."""
        record = {
            "workflow_id": workflow_id,
            "state": state,
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "metadata": json.dumps(metadata or {}),
        }
        r = await self._get_redis()
        if r is not None:
            await r.hset(f"ammos:workflow:{workflow_id}", mapping=record)
        self._workflow_states[workflow_id] = record
        return record

    async def get_workflow_state(self, workflow_id: str) -> Optional[Dict[str, Any]]:
        r = await self._get_redis()
        if r is not None:
            data = await r.hgetall(f"ammos:workflow:{workflow_id}")
            if data:
                return data
        return self._workflow_states.get(workflow_id)

    async def push_task(
        self,
        queue_name: str,
        task_name: str,
        payload: Dict[str, Any],
        correlation_id: Optional[str] = None,
        workflow_id: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Push task to specified queue (Q1-Q7) via Redis RPUSH or local fallback."""
        if idempotency_key:
            ok = await self.acquire_idempotency_lock(idempotency_key)
            if not ok:
                return {"status": "DUPLICATE_SKIPPED", "idempotency_key": idempotency_key}

        task_id = f"task_{uuid.uuid4()}"
        corr_id = correlation_id or get_correlation_id()

        task_data = {
            "task_id": task_id,
            "queue_name": queue_name,
            "task_name": task_name,
            "workflow_id": workflow_id,
            "correlation_id": corr_id,
            "payload": payload,
            "retry_count": 0,
            "status": "QUEUED",
            "enqueued_at": datetime.now(timezone.utc).isoformat(),
        }

        r = await self._get_redis()
        if r is not None:
            await r.rpush(f"ammos:queue:{queue_name}", json.dumps(task_data))
            task_data["broker"] = "redis"
        elif queue_name in self._in_memory_queues:
            await self._in_memory_queues[queue_name].put(task_data)
            task_data["broker"] = "in_memory_fallback"

        if workflow_id:
            await self.set_workflow_state(workflow_id, "QUEUED", {"task_id": task_id, "queue": queue_name})

        logger.debug("Task enqueued", task_id=task_id, queue_name=queue_name, broker=task_data.get("broker"))
        return task_data

    async def pop_task(self, queue_name: str, timeout_seconds: float = 1.0) -> Optional[Dict[str, Any]]:
        """Pop task from specified queue via Redis LPOP or local fallback."""
        r = await self._get_redis()
        if r is not None:
            raw = await r.lpop(f"ammos:queue:{queue_name}")
            if raw:
                return json.loads(raw)
            return None

        if queue_name not in self._in_memory_queues:
            return None
        q = self._in_memory_queues[queue_name]
        try:
            return await asyncio.wait_for(q.get(), timeout=timeout_seconds)
        except asyncio.TimeoutError:
            return None

    async def retry_or_dlq(self, task_data: Dict[str, Any], error_msg: str) -> str:
        """Retry transient failures via Q6 or move to Q7 Dead Letter Queue once retries exhausted."""
        retries = int(task_data.get("retry_count", 0)) + 1
        task_data["retry_count"] = retries
        task_data["last_error"] = error_msg

        if retries <= self.MAX_RETRIES:
            target = QueueCategory.Q6_RETRY.value if hasattr(QueueCategory, "Q6_RETRY") else "Q6_RETRY"
            task_data["status"] = "RETRY_QUEUED"
        else:
            target = QueueCategory.Q7_DLQ.value if hasattr(QueueCategory, "Q7_DLQ") else "Q7_MANUAL_REVIEW"
            task_data["status"] = "DEAD_LETTER"

        r = await self._get_redis()
        if r is not None:
            await r.rpush(f"ammos:queue:{target}", json.dumps(task_data))
        else:
            if target not in self._in_memory_queues:
                self._in_memory_queues[target] = asyncio.Queue()
            await self._in_memory_queues[target].put(task_data)
        return target

    async def get_backend_status(self) -> Dict[str, Any]:
        r = await self._get_redis()
        return {
            "broker": "redis" if r is not None else "in_memory_fallback",
            "redis_connected": r is not None,
            "redis_url": self.redis_url.split("@")[-1],
        }


# Global Native Queue Manager Singleton
queue_manager = NativeQueueManager()
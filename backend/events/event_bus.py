"""
AI Money Machine OS (AMMOS) - Native Async Event Bus (Redis Pub/Sub + Local Handlers)
"""

import json
import uuid
import asyncio
from typing import Dict, Any, Callable, List, Optional
from datetime import datetime, timezone
from pydantic import BaseModel, Field
import redis.asyncio as aioredis
from backend.config import settings
from backend.logging import logger, get_correlation_id


class EventEnvelope(BaseModel):
    """Standard Enterprise Event Envelope"""
    event_id: str = Field(default_factory=lambda: f"evt_{uuid.uuid4()}")
    event_type: str
    correlation_id: str
    payload: Dict[str, Any]
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class NativeEventBus:
    """Async Event Bus with local subscribers and optional Redis Pub/Sub broadcast."""

    def __init__(self):
        self._subscribers: Dict[str, List[Callable]] = {}
        self._redis: Optional[aioredis.Redis] = None
        self._redis_checked: bool = False
        self._redis_ok: bool = False

    def subscribe(self, event_type: str, handler: Callable) -> None:
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(handler)
        logger.info("Subscribed handler to Event Bus", event_type=event_type, handler_name=handler.__name__)

    async def _publish_redis(self, event_type: str, envelope: EventEnvelope) -> bool:
        if self._redis_checked and not self._redis_ok:
            return False
        try:
            if self._redis is None:
                self._redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True, socket_connect_timeout=0.4)
            await self._redis.publish(f"ammos:events:{event_type}", json.dumps(envelope.model_dump()))
            self._redis_checked = True
            self._redis_ok = True
            return True
        except Exception:
            self._redis_checked = True
            self._redis_ok = False
            return False

    async def publish(self, event_type: str, payload: Dict[str, Any], correlation_id: Optional[str] = None) -> EventEnvelope:
        corr_id = correlation_id or get_correlation_id()
        envelope = EventEnvelope(
            event_type=event_type,
            correlation_id=corr_id,
            payload=payload,
        )

        await self._publish_redis(event_type, envelope)

        handlers = self._subscribers.get(event_type, [])
        for handler in handlers:
            try:
                if asyncio.iscoroutinefunction(handler):
                    await handler(envelope)
                else:
                    handler(envelope)
            except Exception as exc:
                logger.error("Error executing event handler", event_type=event_type, error=str(exc))

        return envelope


# Global Event Bus Singleton
event_bus = NativeEventBus()
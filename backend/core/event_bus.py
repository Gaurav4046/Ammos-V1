"""
AI Money Machine OS (AMMOS) v2 - Wave 1 Event Bus
Provides asynchronous event publishing, subscription handling, correlation ID tracking, and retries.
"""

import asyncio
from typing import Dict, Any, List, Callable, Awaitable
import uuid
import structlog

from backend.core.protocol import AgentMessage
from backend.core.module_lifecycle import IModuleLifecycle
from backend.core.config_v2 import wave1_settings

logger = structlog.get_logger("ammos.event_bus")

EventHandler = Callable[[AgentMessage], Awaitable[None]]


class EventSubscription:
    """Represents an active event subscription binding."""

    def __init__(self, subscription_id: str, event_type: str, handler: EventHandler):
        self.subscription_id = subscription_id
        self.event_type = event_type
        self.handler = handler


class EventBus(IModuleLifecycle):
    """Asynchronous Event Bus supporting topic subscriptions, retries, and correlation tracking."""

    def __init__(self):
        self._subscribers: Dict[str, List[EventSubscription]] = {}
        self._subscriptions_by_id: Dict[str, EventSubscription] = {}
        self._published_count: int = 0
        self._delivery_errors: int = 0
        self._retry_count: int = 0
        self._initialized: bool = False

    @property
    def module_name(self) -> str:
        return "EventBus"

    async def initialize(self) -> None:
        self._initialized = True
        logger.info("EventBus initialized")

    async def start(self) -> None:
        logger.info("EventBus active")

    async def stop(self) -> None:
        self._subscribers.clear()
        self._subscriptions_by_id.clear()
        logger.info("EventBus stopped and subscriptions cleared")

    def subscribe(self, event_type: str, handler: EventHandler) -> str:
        """Subscribe an async handler to a specific event type."""
        sub_id = f"sub_{uuid.uuid4().hex[:8]}"
        subscription = EventSubscription(sub_id, event_type, handler)

        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(subscription)
        self._subscriptions_by_id[sub_id] = subscription

        logger.debug("Subscribed handler to event topic", event_type=event_type, subscription_id=sub_id)
        return sub_id

    def unsubscribe(self, subscription_id: str) -> bool:
        """Unsubscribe a handler by subscription ID."""
        if subscription_id not in self._subscriptions_by_id:
            return False

        subscription = self._subscriptions_by_id.pop(subscription_id)
        if subscription.event_type in self._subscribers:
            self._subscribers[subscription.event_type] = [
                s for s in self._subscribers[subscription.event_type]
                if s.subscription_id != subscription_id
            ]
        logger.debug("Unsubscribed event handler", subscription_id=subscription_id)
        return True

    async def publish(self, event_type: str, message: AgentMessage) -> int:
        """Publish an event message to all subscribed handlers asynchronously."""
        self._published_count += 1
        subscriptions = self._subscribers.get(event_type, [])

        logger.info(
            "Publishing event",
            event_type=event_type,
            correlation_id=message.correlation_id,
            subscriber_count=len(subscriptions)
        )

        delivered = 0
        for sub in subscriptions:
            try:
                await sub.handler(message)
                delivered += 1
            except Exception as exc:
                self._delivery_errors += 1
                logger.error(
                    "Error executing event handler",
                    event_type=event_type,
                    subscription_id=sub.subscription_id,
                    correlation_id=message.correlation_id,
                    error=str(exc)
                )

        return delivered

    async def publish_with_retry(
        self,
        event_type: str,
        message: AgentMessage,
        max_retries: int = wave1_settings.EVENT_BUS_MAX_RETRIES,
        backoff_seconds: float = wave1_settings.EVENT_BUS_RETRY_BACKOFF
    ) -> bool:
        """Publish an event with automatic exponential backoff retries on delivery failure."""
        attempt = 0
        while attempt < max_retries:
            try:
                delivered = await self.publish(event_type, message)
                if delivered > 0 or len(self._subscribers.get(event_type, [])) == 0:
                    return True
            except Exception as exc:
                self._retry_count += 1
                attempt += 1
                logger.warning(
                    "Event publish attempt failed, retrying...",
                    attempt=attempt,
                    max_retries=max_retries,
                    event_type=event_type,
                    error=str(exc)
                )
                await asyncio.sleep(backoff_seconds * (2 ** (attempt - 1)))

        logger.error(
            "Event publish failed after maximum retries",
            event_type=event_type,
            correlation_id=message.correlation_id
        )
        return False

    def get_health(self) -> Dict[str, Any]:
        """Return EventBus operational health and metrics snapshot."""
        total_subscribers = sum(len(subs) for subs in self._subscribers.values())
        return {
            "status": "HEALTHY" if self._initialized else "UNINITIALIZED",
            "published_events_count": self._published_count,
            "total_topics_count": len(self._subscribers),
            "total_subscribers_count": total_subscribers,
            "delivery_errors_count": self._delivery_errors,
            "retry_count": self._retry_count
        }


# Global EventBus Singleton
event_bus = EventBus()

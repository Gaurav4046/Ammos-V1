"""
AI Money Machine OS (AMMOS) v2 - Wave 6 Marketplace Integration Manager
Central orchestrator integrating 17 marketplace connectors, deduplication, spam rejection, Wave 2 ingestion, and Wave 1 foundation components.
"""

from typing import Dict, Any, List, Optional
import structlog

from backend.core.module_lifecycle import IModuleLifecycle
from backend.core.event_bus import event_bus
from backend.core.queue_foundation import queue_foundation, QueuePriority
from backend.core.master_brain import master_brain
from backend.core.agent_registry import agent_registry
from backend.core.memory_layer import memory_layer
from backend.core.protocol import AgentMessage, MessageType, MessagePriority, MessagePayload

from backend.opportunity.manager import opportunity_manager
from backend.opportunity.models import OpportunityCreateSchema, OpportunityItem

from backend.marketplace.models import NormalizedOpportunity, ManualImportRequestSchema
from backend.marketplace.registry import connector_registry, ConnectorRegistry
from backend.marketplace.scheduler import MarketplaceScheduler
from backend.marketplace.engines import (
    OpportunityDeduplicator,
    OpportunityNormalizer,
    SpamDetectionEngine
)
from backend.marketplace.repository import MarketplaceRepository
from backend.marketplace.diagnostics import ConnectorDiagnostics

logger = structlog.get_logger("ammos.marketplace.manager")


class MarketplaceIntegrationManager(IModuleLifecycle):
    """Central Orchestrator for Wave 6 Marketplace & Lead Acquisition Layer."""

    def __init__(self):
        self.registry = connector_registry
        self.scheduler = MarketplaceScheduler(self.registry)
        self.deduplicator = OpportunityDeduplicator()
        self.normalizer = OpportunityNormalizer()
        self.spam_engine = SpamDetectionEngine()
        self.repository = MarketplaceRepository()
        self.diagnostics = ConnectorDiagnostics(self.registry)

        self._initialized: bool = False
        self._running: bool = False
        self._total_discovered_counter: int = 0
        self._total_rejected_spam_counter: int = 0
        self._total_rejected_duplicate_counter: int = 0

    @property
    def module_name(self) -> str:
        return "MarketplaceIntegrationManager"

    async def initialize(self) -> None:
        self._initialized = True
        logger.info("MarketplaceIntegrationManager initialized")

    async def start(self) -> None:
        self._running = True
        await self.scheduler.start()
        logger.info("MarketplaceIntegrationManager active with 17 connectors ready")

    async def stop(self) -> None:
        self._running = False
        await self.scheduler.stop()
        self.repository.clear()
        self.deduplicator.clear()
        logger.info("MarketplaceIntegrationManager stopped and repository cleared")

    async def process_and_ingest_opportunity(self, lead: NormalizedOpportunity) -> Optional[OpportunityItem]:
        """
        Full Lead Acquisition Pipeline:
        Spam Check -> Deduplication -> Normalization -> Repository Save -> Wave 2 Ingestion -> Memory -> Event Bus -> Queue.
        """
        # 1. Spam & Incomplete Job Check
        is_spam, reason = self.spam_engine.is_spam(lead.title, lead.description, lead.budget)
        if is_spam:
            self._total_rejected_spam_counter += 1
            logger.info("Lead rejected as spam/incomplete", title=lead.title, reason=reason)
            return None

        # 2. Deduplication Check
        if self.deduplicator.is_duplicate(lead):
            self._total_rejected_duplicate_counter += 1
            logger.info("Lead rejected as duplicate", title=lead.title)
            return None

        # 3. Normalization (Profit, Priority, Difficulty, Risk, Expected Value)
        normalized = self.normalizer.normalize(lead)

        # 4. Save in Marketplace Repository
        self.repository.save(normalized)
        self._total_discovered_counter += 1

        # 5. Ingest into Wave 2 Opportunity Engine
        ingest_schema = OpportunityCreateSchema(
            source=normalized.source,
            provider=normalized.provider,
            title=normalized.title,
            description=normalized.description,
            category=normalized.category,
            required_skills=normalized.skills,
            estimated_budget=normalized.budget,
            metadata=normalized.normalized_metadata
        )
        opportunity_item = await opportunity_manager.ingest_opportunity(ingest_schema)

        # --- WAVE 1 INTEGRATIONS ---

        # Memory Layer Storage
        memory_layer.working_memory.set(
            key=normalized.id,
            value=normalized.model_dump(),
            ttl_seconds=3600,
            namespace="marketplace_leads"
        )
        memory_layer.long_term_memory.save_entity("marketplace_opportunity", normalized.id, normalized.model_dump())

        # Event Bus Publishing
        event_msg = AgentMessage(
            correlation_id=f"mkt_corr_{normalized.id}",
            sender_id="MarketplaceIntegrationManager",
            message_type=MessageType.EVENT,
            priority=MessagePriority.NORMAL,
            payload=MessagePayload(
                action="MARKETPLACE_OPPORTUNITY_DISCOVERED",
                data={
                    "normalized_id": normalized.id,
                    "opportunity_id": opportunity_item.id,
                    "provider": normalized.provider,
                    "title": normalized.title,
                    "priority_score": normalized.priority_score
                }
            )
        )
        await event_bus.publish("MARKETPLACE_OPPORTUNITY_DISCOVERED", event_msg)

        # Queue Foundation Task Push
        await queue_foundation.push_task(
            priority=QueuePriority.Q2_INGESTION,
            task_name="process_discovered_opportunity",
            payload={"normalized_id": normalized.id, "opportunity_id": opportunity_item.id},
            correlation_id=f"mkt_corr_{normalized.id}"
        )

        logger.info("Successfully processed and ingested marketplace opportunity", norm_id=normalized.id, opp_id=opportunity_item.id)
        return opportunity_item

    async def run_connector(self, connector_id: str) -> List[NormalizedOpportunity]:
        """Run a single connector and process discovered leads."""
        raw_leads = await self.scheduler.run_single_connector(connector_id)
        processed = []

        for lead in raw_leads:
            opp_item = await self.process_and_ingest_opportunity(lead)
            if opp_item:
                processed.append(lead)

        return processed

    async def run_all_connectors(self) -> List[NormalizedOpportunity]:
        """Run all enabled connectors and process all discovered leads."""
        raw_leads = await self.scheduler.run_all_enabled_connectors()
        processed = []

        for lead in raw_leads:
            opp_item = await self.process_and_ingest_opportunity(lead)
            if opp_item:
                processed.append(lead)

        return processed

    def get_health(self) -> Dict[str, Any]:
        """Return Marketplace Layer operational health report."""
        diag = self.diagnostics.get_full_diagnostics()
        return {
            "status": "HEALTHY" if self._initialized and self._running else "UNINITIALIZED",
            "total_discovered_counter": self._total_discovered_counter,
            "total_rejected_spam_counter": self._total_rejected_spam_counter,
            "total_rejected_duplicate_counter": self._total_rejected_duplicate_counter,
            "connector_diagnostics": diag
        }


# Global Singleton Instance
marketplace_manager = MarketplaceIntegrationManager()

"""
AI Money Machine OS (AMMOS) v2 - Wave 2 Opportunity Manager Orchestrator
Central orchestrator enforcing Wave 2 requirements and deep integration with Wave 1 foundation modules.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import structlog

from backend.core.module_lifecycle import IModuleLifecycle
from backend.core.event_bus import event_bus
from backend.core.queue_foundation import queue_foundation, QueuePriority
from backend.core.master_brain import master_brain
from backend.core.agent_registry import agent_registry
from backend.core.memory_layer import memory_layer
from backend.core.protocol import AgentMessage, MessageType, MessagePriority, MessagePayload

from backend.opportunity.models import (
    OpportunityItem,
    OpportunityStatus,
    OpportunityCreateSchema
)
from backend.opportunity.repository import OpportunityRepository
from backend.opportunity.engines import (
    OpportunityScoringEngine,
    OpportunityRiskAnalyzer,
    OpportunityProfitEstimator,
    OpportunityPriorityCalculator
)
from backend.opportunity.providers import (
    IOpportunityProvider,
    MockEtsyProvider,
    MockUpworkProvider,
    MockGumroadProvider,
    MockWebScraperProvider
)
from backend.opportunity.universal_decision_engine import universal_decision_engine

logger = structlog.get_logger("ammos.opportunity.manager")


class OpportunityManager(IModuleLifecycle):
    """Central Manager for Wave 2 Opportunity Intelligence Engine."""

    def __init__(self):
        self.repository = OpportunityRepository()
        self.scoring_engine = OpportunityScoringEngine()
        self.risk_analyzer = OpportunityRiskAnalyzer()
        self.profit_estimator = OpportunityProfitEstimator()
        self.priority_calculator = OpportunityPriorityCalculator()

        self.providers: List[IOpportunityProvider] = [
            MockEtsyProvider(),
            MockUpworkProvider(),
            MockGumroadProvider(),
            MockWebScraperProvider()
        ]

        self._initialized: bool = False
        self._running: bool = False
        self._ingested_count: int = 0
        self._poll_count: int = 0

    @property
    def module_name(self) -> str:
        return "OpportunityManager"

    async def initialize(self) -> None:
        self._initialized = True
        logger.info("OpportunityManager initialized")

    async def start(self) -> None:
        self._running = True
        logger.info("OpportunityManager active")

    async def stop(self) -> None:
        self._running = False
        self.repository.clear()
        logger.info("OpportunityManager stopped and repository cleared")

    async def ingest_opportunity(self, schema: OpportunityCreateSchema) -> OpportunityItem:
        """Ingest a new raw opportunity, calculate scores, store in repo, and trigger Wave 1 integrations."""
        now_iso = datetime.now(timezone.utc).isoformat()
        budget = schema.estimated_budget or 500.0
        skills = schema.required_skills or []
        category = schema.category or "GENERAL"
        desc = schema.description or ""

        # 1. Evaluate Universal Project Decision Engine V2
        universal_res = universal_decision_engine.evaluate_project(
            title=schema.title,
            stated_budget=budget,
            description=desc,
            required_skills=skills,
            category=category,
            source=schema.source,
            provider=schema.provider
        )

        # 2. Calculate Confidence & Risk Scores
        confidence = self.scoring_engine.calculate_confidence_score(
            budget=budget,
            title=schema.title,
            description=desc,
            required_skills=skills,
            category=category
        )

        risk = self.risk_analyzer.analyze_risk(
            budget=budget,
            description=desc,
            required_skills=skills,
            category=category
        )

        # 3. Estimate Profitability Metrics from Universal Engine
        estimated_cost = universal_res.commercials.internal_cost_usd
        estimated_profit = universal_res.commercials.net_profit_usd
        estimated_hours = universal_res.estimated_human_hours + universal_res.estimated_ai_hours

        # 4. Calculate Priority Score
        priority = self.priority_calculator.calculate_priority(
            confidence_score=confidence,
            risk_score=risk,
            estimated_budget=budget,
            estimated_profit=estimated_profit
        )

        # Determine initial status (SCORED upon raw ingestion)
        initial_status = OpportunityStatus.SCORED

        metadata = schema.metadata or {}
        metadata["universal_decision"] = universal_res.model_dump()
        metadata["brain_decision"] = universal_res.decision.value

        # 5. Build OpportunityItem
        item = OpportunityItem(
            source=schema.source,
            provider=schema.provider,
            title=schema.title,
            description=desc,
            category=universal_res.decomposition.detected_domain,
            required_skills=skills,
            estimated_budget=budget,
            estimated_cost=estimated_cost,
            estimated_profit=estimated_profit,
            estimated_hours=estimated_hours,
            confidence_score=confidence,
            risk_score=risk,
            priority_score=priority,
            status=initial_status,
            created_at=now_iso,
            updated_at=now_iso,
            scored_at=now_iso,
            metadata=metadata
        )

        # 6. Save in Repository
        self.repository.save(item)
        self._ingested_count += 1

        # --- WAVE 1 INTEGRATIONS ---

        # Integration 1: Memory Layer Storage
        memory_layer.working_memory.set(
            key=item.id,
            value=item.model_dump(),
            ttl_seconds=3600,
            namespace="opportunities"
        )
        memory_layer.long_term_memory.save_entity("opportunity", item.id, item.model_dump())

        # Integration 2: Agent Registry Skill Match Probe
        for skill in skills:
            matching_agents = agent_registry.find_agents_by_capability(skill)
            if matching_agents:
                logger.debug("Found capable agents for skill", skill=skill, agents=[a.agent_id for a in matching_agents])

        # Integration 3: Master Brain Decision Coordinator Evaluation
        decision = master_brain.decision_coordinator.evaluate_project_acquisition(
            stated_budget=budget,
            estimated_hours=estimated_hours,
            risk_factor=risk,
            ambiguity_score=risk,
            title=schema.title,
            description=desc,
            required_skills=skills,
            category=category
        )
        item.metadata["brain_decision"] = decision["decision"]

        # Integration 4: Event Bus Publishing
        event_msg = AgentMessage(
            correlation_id=f"opp_corr_{item.id}",
            sender_id="OpportunityManager",
            message_type=MessageType.EVENT,
            priority=MessagePriority.HIGH if priority >= 70.0 else MessagePriority.NORMAL,
            payload=MessagePayload(
                action="OPPORTUNITY_SCORED",
                data={"opportunity_id": item.id, "title": item.title, "priority_score": priority}
            )
        )
        await event_bus.publish("OPPORTUNITY_SCORED", event_msg)

        # Integration 5: Queue Foundation Task Push
        target_priority = QueuePriority.Q1_EXECUTIVE if priority >= 80.0 else QueuePriority.Q2_INGESTION
        await queue_foundation.push_task(
            priority=target_priority,
            task_name="process_opportunity",
            payload={"opportunity_id": item.id, "title": item.title},
            correlation_id=f"opp_corr_{item.id}"
        )

        logger.info("Successfully ingested & integrated Opportunity", opp_id=item.id, title=item.title, priority=priority)
        return item

    async def poll_providers(self) -> List[OpportunityItem]:
        """Poll all registered providers and ingest discovered opportunities."""
        self._poll_count += 1
        ingested_items = []

        logger.info("Polling opportunity providers", count=len(self.providers))
        for provider in self.providers:
            try:
                raw_schemas = await provider.fetch_opportunities()
                for schema in raw_schemas:
                    item = await self.ingest_opportunity(schema)
                    ingested_items.append(item)
            except Exception as exc:
                logger.error("Error polling provider", provider=provider.provider_name, error=str(exc))

        logger.info("Completed provider polling cycle", total_ingested=len(ingested_items))
        return ingested_items

    async def transition_status(self, opp_id: str, new_status: OpportunityStatus) -> Optional[OpportunityItem]:
        """Transition an opportunity's status and publish status change event."""
        item = self.repository.get_by_id(opp_id)
        if not item:
            return None

        old_status = item.status
        item.status = new_status
        updated = self.repository.save(item)

        # Publish status event
        event_msg = AgentMessage(
            correlation_id=f"opp_trans_{opp_id}",
            sender_id="OpportunityManager",
            message_type=MessageType.EVENT,
            payload=MessagePayload(
                action="OPPORTUNITY_STATUS_CHANGED",
                data={"opportunity_id": opp_id, "old_status": old_status.value, "new_status": new_status.value}
            )
        )
        await event_bus.publish("OPPORTUNITY_STATUS_CHANGED", event_msg)

        logger.info("Transitioned opportunity status", opp_id=opp_id, old_status=old_status.value, new_status=new_status.value)
        return updated

    def get_health(self) -> Dict[str, Any]:
        """Return OpportunityManager health report."""
        items = self.repository.list_all()
        status_counts = {}
        for item in items:
            s = item.status.value
            status_counts[s] = status_counts.get(s, 0) + 1

        provider_statuses = [p.get_status() for p in self.providers]

        return {
            "status": "HEALTHY" if self._initialized and self._running else "UNINITIALIZED",
            "total_opportunities": len(items),
            "ingested_count": self._ingested_count,
            "poll_cycles_count": self._poll_count,
            "status_distribution": status_counts,
            "providers_count": len(self.providers),
            "provider_statuses": provider_statuses
        }


# Global OpportunityManager Singleton
opportunity_manager = OpportunityManager()

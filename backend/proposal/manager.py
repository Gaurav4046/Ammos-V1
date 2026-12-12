"""
AI Money Machine OS (AMMOS) v2 - Wave 4 Proposal Manager Orchestrator
Central orchestrator managing proposal generation, Telegram CEO approval routing, approval workflow state transitions, and Wave 1-3 integrations.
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

from backend.opportunity.manager import opportunity_manager
from backend.requirement.manager import requirement_manager
from backend.integrations.telegram_bot import telegram_bot

from backend.proposal.models import (
    ProposalItem,
    ProposalStatus,
    GenerateProposalRequestSchema,
    ProposalDocument
)
from backend.proposal.generator import ProposalGenerator
from backend.proposal.repository import ProposalRepository

logger = structlog.get_logger("ammos.proposal.manager")


class ProposalManager(IModuleLifecycle):
    """Central Manager for Wave 4 Proposal & Client Acquisition Engine."""

    def __init__(self):
        self.repository = ProposalRepository()
        self.generator = ProposalGenerator()
        self._initialized: bool = False
        self._running: bool = False
        self._generated_count: int = 0

    @property
    def module_name(self) -> str:
        return "ProposalManager"

    async def initialize(self) -> None:
        self._initialized = True
        logger.info("ProposalManager initialized")

    async def start(self) -> None:
        self._running = True
        logger.info("ProposalManager active")

    async def stop(self) -> None:
        self._running = False
        self.repository.clear()
        logger.info("ProposalManager stopped and repository cleared")

    async def generate_proposal(self, request: GenerateProposalRequestSchema) -> ProposalItem:
        """Generate a complete 14-section Proposal, route to Telegram for CEO approval, and execute Wave 1-3 integrations."""
        # 1. Fetch Requirement Analysis (Wave 3 Integration)
        req_data = {}
        if request.requirement_id:
            req_item = requirement_manager.repository.get_by_id(request.requirement_id)
            if req_item:
                req_data = req_item.model_dump()

        # Fallback if no requirement analysis provided
        if not req_data:
            req_data = {
                "project_summary": request.title or "Custom Software Solution",
                "deliverables": ["Production Application Codebase", "API Documentation"],
                "wbs": [],
                "estimated_time": 24.0,
                "risk_level": "LOW",
                "estimated_cost": 1200.0,
                "estimated_profit": 1200.0
            }

        # 2. Fetch Opportunity Data (Wave 2 Integration)
        opp_data = {}
        if request.opportunity_id:
            opp_item = opportunity_manager.repository.get_by_id(request.opportunity_id)
            if opp_item:
                opp_data = opp_item.model_dump()

        title = request.title or opp_data.get("title") or req_data.get("project_summary", "Client Proposal")
        category = opp_data.get("category", "WEB_DEVELOPMENT")
        client_id = request.client_id or "client_default"

        # 3. Generate 14-Section Document
        document = self.generator.generate_proposal_document(
            title=title,
            category=category,
            requirement_analysis=req_data,
            opportunity_data=opp_data,
            client_id=client_id,
            target_budget=request.target_budget
        )

        now_iso = datetime.now(timezone.utc).isoformat()

        # 4. Create ProposalItem in GENERATED state
        item = ProposalItem(
            opportunity_id=request.opportunity_id,
            requirement_id=request.requirement_id,
            client_id=client_id,
            title=title,
            document=document,
            status=ProposalStatus.GENERATED,
            created_at=now_iso,
            updated_at=now_iso,
            metadata=request.metadata or {}
        )

        self.repository.save(item)
        self._generated_count += 1

        # --- APPROVAL WORKFLOW & TELEGRAM ROUTING ---

        # Transition status to WAITING_APPROVAL
        self.repository.update_status(item.id, ProposalStatus.WAITING_APPROVAL)

        # Telegram CEO Router Integration
        try:
            tg_msg_id = await telegram_bot.send_proposal_approval_request(
                proposal_id=item.id,
                client_name=client_id,
                title=title,
                final_price=document.pricing.get("final_price", 0.0),
                margin_percent=document.profit.get("margin_percent", 50.0)
            )
            item.telegram_message_id = str(tg_msg_id) if tg_msg_id else None
            self.repository.save(item)
        except Exception as exc:
            logger.warning("Telegram approval dispatch skipped (NOT_CONFIGURED or failed)", error=str(exc))
            item.telegram_message_id = None
            self.repository.save(item)

        # --- WAVE 1 INTEGRATIONS ---

        # Integration 1: Memory Layer Storage
        memory_layer.working_memory.set(
            key=item.id,
            value=item.model_dump(),
            ttl_seconds=3600,
            namespace="proposals"
        )
        memory_layer.long_term_memory.save_entity("proposal", item.id, item.model_dump())

        # Integration 2: Master Brain Decision Coordinator Evaluation
        master_brain.decision_coordinator.evaluate_project_acquisition(
            stated_budget=document.pricing.get("final_price", 0.0),
            estimated_hours=document.profit.get("estimated_cost", 1000.0) / 50.0
        )

        # Integration 3: Event Bus Publishing
        event_msg = AgentMessage(
            correlation_id=f"prop_corr_{item.id}",
            sender_id="ProposalManager",
            message_type=MessageType.EVENT,
            priority=MessagePriority.HIGH,
            payload=MessagePayload(
                action="PROPOSAL_WAITING_APPROVAL",
                data={
                    "proposal_id": item.id,
                    "title": title,
                    "final_price": document.pricing.get("final_price"),
                    "telegram_message_id": item.telegram_message_id
                }
            )
        )
        await event_bus.publish("PROPOSAL_WAITING_APPROVAL", event_msg)

        # Integration 4: Queue Foundation Push
        await queue_foundation.push_task(
            priority=QueuePriority.Q1_EXECUTIVE,
            task_name="process_proposal_approval",
            payload={"proposal_id": item.id, "title": title},
            correlation_id=f"prop_corr_{item.id}"
        )

        logger.info("Successfully generated proposal & routed to Telegram for approval", prop_id=item.id, price=document.pricing.get("final_price"))
        return item

    async def approve_proposal(self, prop_id: str) -> Optional[ProposalItem]:
        """Transition proposal state to APPROVED and publish event."""
        updated = self.repository.update_status(prop_id, ProposalStatus.APPROVED)
        if updated:
            event_msg = AgentMessage(
                correlation_id=f"prop_app_{prop_id}",
                sender_id="ProposalManager",
                message_type=MessageType.EVENT,
                payload=MessagePayload(action="PROPOSAL_APPROVED", data={"proposal_id": prop_id})
            )
            await event_bus.publish("PROPOSAL_APPROVED", event_msg)
            logger.info("Proposal APPROVED", prop_id=prop_id)
        return updated

    async def submit_proposal(self, prop_id: str) -> Optional[ProposalItem]:
        """Transition proposal state to SUBMITTED and publish event."""
        updated = self.repository.update_status(prop_id, ProposalStatus.SUBMITTED)
        if updated:
            event_msg = AgentMessage(
                correlation_id=f"prop_sub_{prop_id}",
                sender_id="ProposalManager",
                message_type=MessageType.EVENT,
                payload=MessagePayload(action="PROPOSAL_SUBMITTED", data={"proposal_id": prop_id})
            )
            await event_bus.publish("PROPOSAL_SUBMITTED", event_msg)
            logger.info("Proposal SUBMITTED to client", prop_id=prop_id)
        return updated

    async def reject_proposal(self, prop_id: str) -> Optional[ProposalItem]:
        """Transition proposal state to REJECTED and publish event."""
        updated = self.repository.update_status(prop_id, ProposalStatus.REJECTED)
        if updated:
            event_msg = AgentMessage(
                correlation_id=f"prop_rej_{prop_id}",
                sender_id="ProposalManager",
                message_type=MessageType.EVENT,
                payload=MessagePayload(action="PROPOSAL_REJECTED", data={"proposal_id": prop_id})
            )
            await event_bus.publish("PROPOSAL_REJECTED", event_msg)
            logger.info("Proposal REJECTED", prop_id=prop_id)
        return updated

    async def accept_proposal(self, prop_id: str) -> Optional[ProposalItem]:
        """Transition proposal state to ACCEPTED (Client Accepted)."""
        updated = self.repository.update_status(prop_id, ProposalStatus.ACCEPTED)
        if updated:
            event_msg = AgentMessage(
                correlation_id=f"prop_acc_{prop_id}",
                sender_id="ProposalManager",
                message_type=MessageType.EVENT,
                payload=MessagePayload(action="PROPOSAL_ACCEPTED", data={"proposal_id": prop_id})
            )
            await event_bus.publish("PROPOSAL_ACCEPTED", event_msg)
            logger.info("Proposal ACCEPTED by client", prop_id=prop_id)
        return updated

    def get_health(self) -> Dict[str, Any]:
        """Return ProposalManager operational health report."""
        items = self.repository.list_all()
        status_counts = {}
        for item in items:
            s = item.status.value
            status_counts[s] = status_counts.get(s, 0) + 1

        prices = [i.document.pricing.get("final_price", 0.0) for i in items]
        avg_price = round(sum(prices) / len(prices), 2) if prices else 0.0

        return {
            "status": "HEALTHY" if self._initialized and self._running else "UNINITIALIZED",
            "total_proposals": len(items),
            "generated_counter": self._generated_count,
            "average_proposal_value_usd": avg_price,
            "status_distribution": status_counts
        }


# Global ProposalManager Singleton
proposal_manager = ProposalManager()

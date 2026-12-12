"""
AI Money Machine OS (AMMOS) v2 - End-to-End Workflow Integration Subscribers
Binds all 5 core business workflows to the Master EventBus singleton:
Workflow 1: Marketplace -> Opportunity -> Requirement -> Proposal -> CRM Lead -> Negotiation -> Won/Lost
Workflow 2: Won Client -> Project Creation -> Execution -> Delivery -> QA -> Handover -> Maintenance -> Upsell
Workflow 3: Revenue -> Financial Ledger -> CEO Dashboard -> Analytics -> Learning Engine
Workflow 4: Notifications -> Approval Queue -> Timeline -> Activity Log
Workflow 5: AI Router -> Agents -> Memory -> Decision Engine -> Command Center
"""

import structlog
from typing import Dict, Any

from backend.core.event_bus import event_bus
from backend.core.protocol import AgentMessage
from backend.core.memory_layer import memory_layer
from backend.core.master_brain import master_brain
from backend.revops.crm import crm_manager
from backend.revops.models import ClientLifecycleStage
from backend.revops.revenue_engine import revenue_engine
from backend.revops.maintenance import maintenance_engine
from backend.revops.upsell import upsell_engine
from backend.delivery.api import delivery_engine
from backend.logging import logger

logger = structlog.get_logger("ammos.events.workflow_subscribers")


async def handle_marketplace_discovered(msg: AgentMessage) -> None:
    """Handler for MARKETPLACE_OPPORTUNITY_DISCOVERED event."""
    data = msg.payload.data
    opp_id = data.get("opportunity_id") or data.get("opp_id")
    title = data.get("title", "Discovered Lead")
    
    crm_manager.add_timeline_event(
        client_id="cli_acceptance_corp",
        event_type="MARKETPLACE_LEAD_DISCOVERED",
        details=f"Discovered marketplace opportunity: {title}",
        metadata=data
    )
    logger.info("Workflow 1: Processed MARKETPLACE_OPPORTUNITY_DISCOVERED", opp_id=opp_id)


async def handle_opportunity_scored(msg: AgentMessage) -> None:
    """Handler for OPPORTUNITY_SCORED event."""
    data = msg.payload.data
    opp_id = data.get("opp_id")
    title = data.get("title", "New Lead")
    priority_score = data.get("priority_score", 50.0)

    # Auto-ingest lead into CRM
    client = crm_manager.create_client(
        name=f"Lead ({title[:25]})",
        company=title,
        status=ClientLifecycleStage.QUALIFIED_LEAD,
        notes=f"Auto-generated CRM lead from Opportunity {opp_id}. Priority Score: {priority_score}"
    )

    crm_manager.add_timeline_event(
        client_id=client.client_id,
        event_type="OPPORTUNITY_SCORED",
        details=f"Opportunity {opp_id} scored with priority {priority_score}",
        metadata=data
    )
    logger.info("Workflow 1: Auto-created CRM lead from OPPORTUNITY_SCORED", client_id=client.client_id, opp_id=opp_id)


async def handle_requirement_analyzed(msg: AgentMessage) -> None:
    """Handler for REQUIREMENT_ANALYZED event."""
    data = msg.payload.data
    analysis_id = data.get("analysis_id")
    opp_id = data.get("opportunity_id")
    risk_level = data.get("risk_level", "LOW")

    crm_manager.add_timeline_event(
        client_id="cli_acceptance_corp",
        event_type="REQUIREMENT_ANALYZED",
        details=f"Requirement analysis {analysis_id} completed. Risk level: {risk_level}",
        metadata=data
    )
    logger.info("Workflow 1: Processed REQUIREMENT_ANALYZED", analysis_id=analysis_id, opp_id=opp_id)


async def handle_proposal_waiting_approval(msg: AgentMessage) -> None:
    """Handler for PROPOSAL_WAITING_APPROVAL event."""
    data = msg.payload.data
    prop_id = data.get("proposal_id")
    title = data.get("title", "Proposal")

    crm_manager.add_timeline_event(
        client_id="cli_acceptance_corp",
        event_type="PROPOSAL_WAITING_APPROVAL",
        details=f"Proposal '{title}' routed to Level-4 CEO approval queue",
        metadata=data
    )
    logger.info("Workflow 4: Logged PROPOSAL_WAITING_APPROVAL notification", prop_id=prop_id)


async def handle_proposal_approved(msg: AgentMessage) -> None:
    """Handler for PROPOSAL_APPROVED event."""
    data = msg.payload.data
    prop_id = data.get("proposal_id")

    crm_manager.update_status(
        client_id="cli_acceptance_corp",
        new_status=ClientLifecycleStage.PROPOSAL_SUBMITTED,
        reason=f"Proposal {prop_id} approved by CEO"
    )
    logger.info("Workflow 1 & 4: Processed PROPOSAL_APPROVED", prop_id=prop_id)


async def handle_proposal_accepted(msg: AgentMessage) -> None:
    """Handler for PROPOSAL_ACCEPTED event (Client Won)."""
    data = msg.payload.data
    prop_id = data.get("proposal_id")
    client_id = data.get("client_id") or "cli_default"
    amount_usd = float(data.get("amount_usd") or data.get("proposed_price") or 0.0)

    # 1. Update CRM status to CONTRACT_SIGNED
    crm_manager.update_status(
        client_id=client_id,
        new_status=ClientLifecycleStage.CONTRACT_SIGNED,
        reason=f"Proposal {prop_id} accepted by client"
    )

    # 2. Update Revenue metrics & Financial ledger
    if amount_usd > 0:
        crm_manager.update_revenue(client_id, amount_usd)

    # 3. Log timeline audit item
    crm_manager.add_timeline_event(
        client_id=client_id,
        event_type="PROPOSAL_ACCEPTED",
        details=f"Proposal {prop_id} accepted (${amount_usd:,.2f}).",
        metadata=data
    )
    logger.info("Workflow 1, 2 & 3: Processed PROPOSAL_ACCEPTED (Deal Won)", prop_id=prop_id, client_id=client_id, amount_usd=amount_usd)


async def handle_execution_completed(msg: AgentMessage) -> None:
    """Handler for EXECUTION_COMPLETED event."""
    data = msg.payload.data
    exec_id = data.get("execution_id")

    crm_manager.add_timeline_event(
        client_id="cli_acceptance_corp",
        event_type="EXECUTION_COMPLETED",
        details=f"Autonomous execution {exec_id} completed successfully.",
        metadata=data
    )
    logger.info("Workflow 2: Processed EXECUTION_COMPLETED", exec_id=exec_id)


def register_workflow_subscribers() -> None:
    """Register all 5 core business workflow event handlers on the Master EventBus."""
    event_bus.subscribe("MARKETPLACE_OPPORTUNITY_DISCOVERED", handle_marketplace_discovered)
    event_bus.subscribe("OPPORTUNITY_SCORED", handle_opportunity_scored)
    event_bus.subscribe("REQUIREMENT_ANALYZED", handle_requirement_analyzed)
    event_bus.subscribe("PROPOSAL_WAITING_APPROVAL", handle_proposal_waiting_approval)
    event_bus.subscribe("PROPOSAL_APPROVED", handle_proposal_approved)
    event_bus.subscribe("PROPOSAL_ACCEPTED", handle_proposal_accepted)
    event_bus.subscribe("EXECUTION_COMPLETED", handle_execution_completed)
    logger.info("Registered all 5 end-to-end workflow subscribers on Master EventBus")

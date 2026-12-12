"""
AI Money Machine OS (AMMOS) v2 - Revenue Operations Service
High-level application service bridging Master Brain events with RevOps engines.
"""

from typing import Dict, Any, List, Optional
import structlog

from backend.revops.models import (
    RevenueDashboardMetrics, ClientRecord, ClientLifecycleStage, FollowupTask,
    MaintenanceContractRecord, UpsellSignalRecord, NegotiationRecord,
    BusinessDecisionRecord
)
from backend.revops.crm import crm_manager
from backend.revops.followup import followup_engine
from backend.revops.revenue_engine import revenue_engine
from backend.revops.maintenance import maintenance_engine
from backend.revops.upsell import upsell_engine
from backend.revops.negotiation import negotiation_engine
from backend.revops.decision_engine import decision_engine

logger = structlog.get_logger("ammos.services.revops_service")


class RevOpsService:
    """Enterprise RevOps Application Service."""

    def get_dashboard_summary(self) -> Dict[str, Any]:
        """Fetch unified executive dashboard summary."""
        clients = [c.model_dump() for c in crm_manager.list_clients()]
        contracts = [c.model_dump() for c in maintenance_engine.list_contracts()]
        metrics = revenue_engine.calculate_metrics([], [], clients, contracts)
        forecast = revenue_engine.predict_revenue_forecast(metrics.mrr_usd, metrics.pipeline_value_usd)
        
        return {
            "metrics": metrics.model_dump(),
            "forecast": forecast,
            "pending_followups": len(followup_engine.list_pending_followups()),
            "active_contracts": len(maintenance_engine.list_contracts()),
            "upsell_opportunities": len(upsell_engine.list_upsell_signals())
        }

    def process_proposal_win(self, client_id: str, deal_amount_usd: float, deal_id: str) -> bool:
        """Process proposal acceptance: update status to WON -> ONBOARDING, update revenue, log timeline."""
        client = crm_manager.get_client(client_id)
        if not client:
            logger.error("Client not found for proposal win", client_id=client_id)
            return False
            
        crm_manager.update_status(client_id, ClientLifecycleStage.WON, reason=f"Proposal accepted for deal {deal_id}")
        crm_manager.update_revenue(client_id, deal_amount_usd)
        crm_manager.add_timeline_event(
            client_id=client_id,
            event_type="PROPOSAL_WON",
            details=f"Deal {deal_id} won with gross revenue ${deal_amount_usd:,.2f}.",
            metadata={"deal_id": deal_id, "amount_usd": deal_amount_usd}
        )
        
        # Schedule onboarding follow-up
        followup_engine.schedule_followup(
            client_id=client_id,
            deal_id=deal_id,
            title="Initiate Client Onboarding & Delivery Kickoff",
            priority="HIGH",
            days_from_now=1,
            next_action="Deploy execution agent pipeline & issue welcome collateral."
        )
        
        # Transition stage to ONBOARDING
        crm_manager.update_status(client_id, ClientLifecycleStage.ONBOARDING, reason="Onboarding touchpoint scheduled")
        logger.info("Successfully processed proposal win", client_id=client_id, deal_id=deal_id, amount=deal_amount_usd)
        return True


# Global Singleton Service
revops_service = RevOpsService()

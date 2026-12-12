"""
AI Money Machine OS (AMMOS) v2 - Revenue Operations REST API Router
Exposes comprehensive RevOps endpoints: CRM 14-stage lifecycle, Searchable Client Timelines,
Follow-up Engine, Maintenance/AMC Contracts, Upsell Signals, Negotiation Strategy, and Business Decision Matrix.
"""

from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException, Query, Depends, status
from pydantic import BaseModel, Field

from backend.revops.models import (
    RevenueDashboardMetrics, ClientRecord, ClientLifecycleStage, FollowupTask,
    MaintenanceContractRecord, UpsellSignalRecord, NegotiationRecord,
    BusinessDecisionRecord, DecisionOutcome, ClientTimelineItem
)
from backend.revops.crm import crm_manager
from backend.revops.followup import followup_engine
from backend.revops.revenue_engine import revenue_engine
from backend.revops.maintenance import maintenance_engine
from backend.revops.upsell import upsell_engine
from backend.revops.negotiation import negotiation_engine
from backend.revops.decision_engine import decision_engine

router = APIRouter(prefix="/api/v1/revops", tags=["Revenue Operations & CRM"])


# Request Schemas
class CreateClientRequest(BaseModel):
    name: str = Field(description="Client contact name")
    company: str = Field(default="Independent Client", description="Client company name")
    email: str = Field(default="", description="Client contact email")
    phone: str = Field(default="", description="Client contact phone number")
    status: ClientLifecycleStage = Field(default=ClientLifecycleStage.LEAD)
    notes: str = Field(default="", description="Internal client account notes")


class UpdateClientStatusRequest(BaseModel):
    status: ClientLifecycleStage = Field(description="Target 14-stage lifecycle status")
    reason: str = Field(default="", description="Reason for status transition")


class ScheduleFollowupRequest(BaseModel):
    client_id: str
    title: str = Field(default="Client Touchpoint Followup")
    deal_id: Optional[str] = None
    priority: str = Field(default="MEDIUM")
    days_from_now: int = Field(default=3)
    next_action: Optional[str] = None


class CreateContractRequest(BaseModel):
    client_id: str
    annual_value_usd: float
    contract_type: str = Field(default="ANNUAL_MAINTENANCE")
    support_tier: str = Field(default="STANDARD")
    duration_days: int = Field(default=365)
    deal_id: Optional[str] = None


class RecordNegotiationRequest(BaseModel):
    deal_id: str
    client_id: str
    offer_type: str = Field(description="INITIAL_PROPOSAL, CLIENT_COUNTER, AGENCY_COUNTER, FINAL_OFFER")
    amount_usd: float
    terms: str = Field(default="")
    counter_offer_amount_usd: Optional[float] = None


class EvaluateDecisionRequest(BaseModel):
    opportunity_id: str
    deal_amount_usd: float
    estimated_cost_usd: float
    risk_score: float
    current_capacity_percent: float
    client_score: float = Field(default=50.0)
    client_id: Optional[str] = None
    deal_id: Optional[str] = None


# Endpoints

@router.get("/metrics", response_model=RevenueDashboardMetrics)
def get_revenue_metrics():
    """Fetch live executive revenue analytics, MRR, ARR, margin, and LTV."""
    clients = [c.model_dump() for c in crm_manager.list_clients()]
    contracts = [c.model_dump() for c in maintenance_engine.list_contracts()]
    return revenue_engine.calculate_metrics([], [], clients, contracts)


@router.get("/forecast")
def get_revenue_forecast():
    """Fetch 30/60/90-day predictive revenue trajectory."""
    metrics = get_revenue_metrics()
    return revenue_engine.predict_revenue_forecast(metrics.mrr_usd, metrics.pipeline_value_usd)


@router.get("/clients", response_model=List[ClientRecord])
def list_clients(status: Optional[ClientLifecycleStage] = None):
    """List all CRM clients, optionally filtered by 14-stage status."""
    return crm_manager.list_clients(status=status)


@router.post("/clients", response_model=ClientRecord, status_code=status.HTTP_201_CREATED)
def create_client(req: CreateClientRequest):
    """Create a new CRM client profile."""
    return crm_manager.create_client(
        name=req.name,
        company=req.company,
        email=req.email,
        phone=req.phone,
        status=req.status,
        notes=req.notes
    )


@router.get("/clients/{client_id}", response_model=ClientRecord)
def get_client(client_id: str):
    """Get specific client record by ID."""
    client = crm_manager.get_client(client_id)
    if not client:
        raise HTTPException(status_code=404, detail=f"Client {client_id} not found.")
    return client


@router.patch("/clients/{client_id}/status", response_model=Dict[str, Any])
def update_client_status(client_id: str, req: UpdateClientStatusRequest):
    """Transition client through 14-stage lifecycle."""
    success = crm_manager.update_status(client_id, req.status, reason=req.reason)
    if not success:
        raise HTTPException(status_code=404, detail=f"Client {client_id} not found.")
    return {"status": "success", "client_id": client_id, "new_stage": req.status.value}


@router.get("/timeline/search", response_model=List[ClientTimelineItem])
def search_timeline(query: str = Query(..., min_length=1), client_id: Optional[str] = None):
    """Search chronological event & interaction stream across clients."""
    return crm_manager.search_timeline(query=query, client_id=client_id)


# Followup Endpoints
@router.get("/followups", response_model=List[FollowupTask])
def list_followups(client_id: Optional[str] = None):
    """List active pending follow-up touchpoints."""
    return followup_engine.list_pending_followups(client_id=client_id)


@router.post("/followups", response_model=FollowupTask, status_code=status.HTTP_201_CREATED)
def schedule_followup(req: ScheduleFollowupRequest):
    """Schedule a new follow-up touchpoint."""
    return followup_engine.schedule_followup(
        client_id=req.client_id,
        title=req.title,
        deal_id=req.deal_id,
        priority=req.priority,
        days_from_now=req.days_from_now,
        next_action=req.next_action
    )


@router.post("/followups/scan-overdue", response_model=List[FollowupTask])
def scan_overdue_followups():
    """Detect overdue follow-ups and escalate priority levels."""
    return followup_engine.detect_missed_and_escalate()


@router.post("/followups/{task_id}/complete")
def complete_followup(task_id: str):
    """Mark follow-up task as completed."""
    success = followup_engine.complete_followup(task_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found.")
    return {"status": "completed", "task_id": task_id}


# Maintenance Endpoints
@router.get("/maintenance", response_model=List[MaintenanceContractRecord])
def list_maintenance_contracts(client_id: Optional[str] = None):
    """List maintenance contracts (AMC & Support SLA)."""
    return maintenance_engine.list_contracts(client_id=client_id)


@router.post("/maintenance", response_model=MaintenanceContractRecord, status_code=status.HTTP_201_CREATED)
def create_maintenance_contract(req: CreateContractRequest):
    """Create new annual maintenance contract."""
    return maintenance_engine.create_contract(
        client_id=req.client_id,
        annual_value_usd=req.annual_value_usd,
        contract_type=req.contract_type,
        support_tier=req.support_tier,
        duration_days=req.duration_days,
        deal_id=req.deal_id
    )


@router.get("/maintenance/expiring")
def get_expiring_contracts(days: int = 30):
    """Detect contracts expiring within specified days."""
    return maintenance_engine.check_expiring_contracts(threshold_days=days)


@router.post("/maintenance/{contract_id}/renewal-draft")
def generate_renewal_draft(contract_id: str):
    """Auto-generate an annual contract renewal proposal draft."""
    try:
        return maintenance_engine.generate_renewal_proposal_draft(contract_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


# Upsell Endpoints
@router.get("/upsell/signals", response_model=List[UpsellSignalRecord])
def list_upsell_signals(client_id: Optional[str] = None):
    """List detected account expansion/upsell signals."""
    return upsell_engine.list_upsell_signals(client_id=client_id)


@router.post("/upsell/scan/{client_id}", response_model=List[UpsellSignalRecord])
def scan_client_upsell(client_id: str):
    """Scan specific client account for upsell opportunities."""
    client = crm_manager.get_client(client_id)
    if not client:
        raise HTTPException(status_code=404, detail=f"Client {client_id} not found.")
    return upsell_engine.analyze_client_for_upsell(client)


# Negotiation Endpoints
@router.post("/negotiation", response_model=NegotiationRecord, status_code=status.HTTP_201_CREATED)
def record_negotiation(req: RecordNegotiationRequest):
    """Record an offer or counter-offer in deal history."""
    return negotiation_engine.record_offer(
        deal_id=req.deal_id,
        client_id=req.client_id,
        offer_type=req.offer_type,
        amount_usd=req.amount_usd,
        terms=req.terms,
        counter_offer_amount_usd=req.counter_offer_amount_usd
    )


@router.get("/negotiation/{deal_id}", response_model=List[NegotiationRecord])
def get_negotiation_history(deal_id: str):
    """Get negotiation history and strategy advice for a deal."""
    return negotiation_engine.get_negotiation_history(deal_id)


# Business Decision Engine Endpoints
@router.post("/decision/evaluate", response_model=BusinessDecisionRecord)
def evaluate_business_decision(req: EvaluateDecisionRequest):
    """Evaluate project proposal against financial, risk, and capacity matrix."""
    return decision_engine.evaluate_opportunity(
        opportunity_id=req.opportunity_id,
        deal_amount_usd=req.deal_amount_usd,
        estimated_cost_usd=req.estimated_cost_usd,
        risk_score=req.risk_score,
        current_capacity_percent=req.current_capacity_percent,
        client_score=req.client_score,
        client_id=req.client_id,
        deal_id=req.deal_id
    )


@router.get("/decision/history", response_model=List[BusinessDecisionRecord])
def list_business_decisions():
    """List history of autonomous business decision recommendations."""
    return decision_engine.list_decisions()

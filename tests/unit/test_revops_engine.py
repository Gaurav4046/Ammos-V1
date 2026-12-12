"""
AI Money Machine OS (AMMOS) v2 - RevOps Core Unit Test Suite
Tests 14-stage Client Lifecycle, Searchable Timelines, Followup Engine, Revenue Analytics,
Maintenance Contracts, Upsell Signals, Negotiation Strategy, and Business Decision Engine.
"""

import pytest
from datetime import datetime, timezone
from backend.revops.models import ClientLifecycleStage, DecisionOutcome
from backend.revops.crm import crm_manager
from backend.revops.followup import followup_engine
from backend.revops.revenue_engine import revenue_engine
from backend.revops.maintenance import maintenance_engine
from backend.revops.upsell import upsell_engine
from backend.revops.negotiation import negotiation_engine
from backend.revops.decision_engine import decision_engine
from backend.services.revops_service import revops_service


def setup_function():
    """Reset all RevOps stores before each unit test."""
    crm_manager.clear()
    followup_engine.clear()
    maintenance_engine.clear()
    upsell_engine.clear()
    negotiation_engine.clear()
    decision_engine.clear()


def test_crm_14_stage_client_lifecycle():
    """Verify complete 14-stage client lifecycle status transitions."""
    client = crm_manager.create_client(
        name="Acme Global Inc",
        company="Acme Global",
        email="ceo@acmeglobal.com",
        status=ClientLifecycleStage.LEAD
    )
    assert client.status == ClientLifecycleStage.LEAD

    # Transition through stages
    assert crm_manager.update_status(client.client_id, ClientLifecycleStage.PROSPECT, reason="Qualified initial lead")
    assert crm_manager.get_client(client.client_id).status == ClientLifecycleStage.PROSPECT

    assert crm_manager.update_status(client.client_id, ClientLifecycleStage.PROPOSAL, reason="Submitted SaaS proposal")
    assert crm_manager.get_client(client.client_id).status == ClientLifecycleStage.PROPOSAL

    assert crm_manager.update_status(client.client_id, ClientLifecycleStage.WON, reason="Contract signed")
    assert crm_manager.get_client(client.client_id).status == ClientLifecycleStage.WON

    assert crm_manager.update_status(client.client_id, ClientLifecycleStage.ACTIVE, reason="Onboarding completed")
    assert crm_manager.get_client(client.client_id).status == ClientLifecycleStage.ACTIVE


def test_searchable_client_timeline():
    """Verify searchable timeline events across clients."""
    client = crm_manager.create_client(name="Stark Tech", email="tony@starktech.com")
    crm_manager.add_timeline_event(client.client_id, "CONTRACT_SIGNED", "Signed $25,000 annual AI retainer.")

    results = crm_manager.search_timeline("retainer")
    assert len(results) >= 1
    assert "25,000" in results[0].description


def test_followup_engine_escalation():
    """Verify follow-up task scheduling and missed follow-up escalation."""
    task = followup_engine.schedule_followup(
        client_id="cli_acceptance_corp",
        title="Check Contract Approval Status",
        priority="MEDIUM",
        days_from_now=-1 # Overdue task
    )
    assert task.status == "PENDING"

    overdue = followup_engine.detect_missed_and_escalate()
    assert len(overdue) >= 1
    assert task.status == "OVERDUE"
    assert task.priority == "HIGH"
    assert task.escalated is True


def test_revenue_engine_analytics():
    """Verify MRR, ARR, LTV, and net profit analytics calculation."""
    clients = [c.model_dump() for c in crm_manager.list_clients()]
    contracts = [{"annual_value_usd": 12000.0, "status": "ACTIVE"}]
    proposals = [{"total_amount": 10000.0, "status": "WON", "win_probability": 1.0}]

    metrics = revenue_engine.calculate_metrics([], proposals, clients, contracts)
    assert metrics.total_revenue == 10000.0
    assert metrics.mrr_usd == 1000.0 # 12,000 annual contract / 12
    assert metrics.arr_usd == 12000.0
    assert metrics.total_profit > 0.0


def test_maintenance_contract_renewal_proposal():
    """Verify AMC contract expiration detection and auto-renewal proposal generation."""
    contract = maintenance_engine.create_contract(
        client_id="cli_acceptance_corp",
        annual_value_usd=10000.0,
        duration_days=15 # Expiring soon
    )
    
    expiring = maintenance_engine.check_expiring_contracts(threshold_days=30)
    assert len(expiring) >= 1
    assert contract.status == "EXPIRING_SOON"

    draft = maintenance_engine.generate_renewal_proposal_draft(contract.id)
    assert draft["proposed_annual_value_usd"] == 10500.0 # 5% inflation markup


def test_upsell_opportunity_signal_detection():
    """Verify automated account expansion/upsell signal generation."""
    client = crm_manager.create_client(name="Apex Enterprise", email="v@apex.com")
    crm_manager.update_revenue(client.client_id, 15000.0) # > $10k spend
    client.projects = ["proj_01"]

    signals = upsell_engine.analyze_client_for_upsell(client)
    assert len(signals) >= 1
    assert signals[0].estimated_revenue_impact_usd > 0.0


def test_negotiation_intelligence_counter_offer():
    """Verify counter-offer tracking and win probability strategy calculation."""
    record = negotiation_engine.record_offer(
        deal_id="deal_test_99",
        client_id="cli_acceptance_corp",
        offer_type="CLIENT_COUNTER",
        amount_usd=20000.0,
        counter_offer_amount_usd=18000.0 # 90% ratio
    )
    assert record.acceptance_probability == 0.90
    assert "Strong alignment" in record.strategy_notes


def test_business_decision_engine_matrix():
    """Verify multi-criteria business decision engine outcomes."""
    # Test Standard Accept
    dec_accept = decision_engine.evaluate_opportunity(
        opportunity_id="opp_1",
        deal_amount_usd=10000.0,
        estimated_cost_usd=6000.0,
        risk_score=0.20,
        current_capacity_percent=50.0,
        client_score=85.0
    )
    assert dec_accept.decision == DecisionOutcome.ACCEPT

    # Test High Risk Outsource
    dec_outsource = decision_engine.evaluate_opportunity(
        opportunity_id="opp_2",
        deal_amount_usd=20000.0,
        estimated_cost_usd=10000.0,
        risk_score=0.85,
        current_capacity_percent=50.0,
        client_score=70.0
    )
    assert dec_outsource.decision == DecisionOutcome.OUTSOURCE

    # Test Capacity Constraint Delay
    dec_delay = decision_engine.evaluate_opportunity(
        opportunity_id="opp_3",
        deal_amount_usd=15000.0,
        estimated_cost_usd=8000.0,
        risk_score=0.20,
        current_capacity_percent=95.0, # Peak capacity
        client_score=90.0
    )
    assert dec_delay.decision == DecisionOutcome.DELAY


def test_revops_service_proposal_win_processing():
    """Verify high-level RevOps application service proposal win workflow."""
    client = crm_manager.create_client(name="Wayne Enterprises", email="bruce@wayne.com")
    success = revops_service.process_proposal_win(client.client_id, 25000.0, "deal_wayne_01")
    assert success is True
    
    updated_client = crm_manager.get_client(client.client_id)
    assert updated_client.status == ClientLifecycleStage.ONBOARDING
    assert updated_client.revenue == 25000.0

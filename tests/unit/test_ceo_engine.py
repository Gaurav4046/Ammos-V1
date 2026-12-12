"""
AI Money Machine OS (AMMOS) v2 - CEO Intelligence & Business Operating System Unit Test Suite
Tests Executive Morning Briefs, Knowledge Graph queries, Financial Intelligence & Valuation, Company Health,
Business Analytics, Predictions, Strategic Decision Intelligence, Command Center, and CEO Service.
"""

import pytest
from backend.ceo.models import StrategicCEODecisionType
from backend.ceo.executive_brief import executive_brief_engine
from backend.ceo.knowledge_graph import business_knowledge_graph_engine
from backend.ceo.financial_intelligence import financial_intelligence_engine
from backend.ceo.company_health import company_health_engine
from backend.ceo.business_analytics import business_analytics_engine
from backend.ceo.prediction_engine import prediction_engine
from backend.ceo.decision_intelligence import decision_intelligence_engine
from backend.ceo.command_center import automation_command_center_engine
from backend.ceo.learning_intelligence import learning_intelligence_engine
from backend.services.ceo_service import ceo_service


def setup_function():
    """Reset all CEO stores before each unit test."""
    executive_brief_engine.clear()
    business_knowledge_graph_engine.clear()
    financial_intelligence_engine.clear()
    business_analytics_engine.clear()
    prediction_engine.clear()
    decision_intelligence_engine.clear()
    learning_intelligence_engine.clear()


def test_executive_morning_brief_generation():
    """Verify generation of Executive Morning Brief and priorities."""
    brief = executive_brief_engine.get_latest_brief()
    assert brief.business_brief != ""
    assert len(brief.priority_list) >= 1
    assert brief.revenue_summary["current_mrr_usd"] >= 0.0


def test_business_knowledge_graph_historical_query():
    """Verify relationship intelligence and 'Where have we seen this before?' queries."""
    from backend.ceo.models import KnowledgeGraphNode
    node = KnowledgeGraphNode(id="node_cli_test", entity_type="CLIENT", entity_id="cli_test", name="Enterprise Client Corp", attributes={"revenue": 10000.0})
    business_knowledge_graph_engine._nodes[node.id] = node
    res = business_knowledge_graph_engine.query_graph("Enterprise Client")
    assert len(res.matching_nodes) >= 1
    assert "Enterprise Client Corp" in res.matching_nodes[0].name
    assert res.insight != ""


def test_financial_intelligence_valuation_and_health():
    """Verify financial metrics, tax reserves, and 3x ARR valuation estimate."""
    fin = financial_intelligence_engine.get_financial_report()
    assert fin.valuation_estimate_usd == fin.arr_usd * 3.0
    assert fin.tax_reserve_usd == fin.profit_usd * 0.20
    assert fin.financial_health_score > 90.0


def test_company_health_audit():
    """Verify company operational capacity, utilization, and health score."""
    health = company_health_engine.run_health_audit()
    assert health.overall_company_health_score > 90.0
    assert health.capacity_percent > 70.0


def test_business_analytics_margins():
    """Verify service margin analytics, fastest delivery, and client LTV."""
    analytics = business_analytics_engine.get_analytics()
    assert len(analytics.most_profitable_services) >= 1
    assert analytics.fastest_delivery_type == "PYTHON_AUTOMATION"
    assert analytics.client_ltv_usd >= 0.0


def test_prediction_engine_forecasting():
    """Verify predictive model results for revenue and hiring."""
    preds = prediction_engine.list_predictions()
    assert len(preds) >= 2
    assert any(p.target_metric == "NEXT_MONTH_REVENUE" for p in preds)


def test_decision_intelligence_recommendations():
    """Verify Master Brain strategic CEO recommendation types."""
    decisions = decision_intelligence_engine.list_decisions()
    assert len(decisions) >= 3
    assert any(d.decision_type == StrategicCEODecisionType.INCREASE_PRICES for d in decisions)


def test_automation_command_center_monitoring():
    """Verify real-time automation command center health tracking."""
    status = automation_command_center_engine.get_command_center_status()
    assert status.active_agents_count == 17
    assert status.overall_status == "HEALTHY"


def test_learning_intelligence_insights():
    """Verify strategic business learning insights logging."""
    insights = learning_intelligence_engine.list_insights()
    assert len(insights) >= 2
    assert any(i.category == "PRICING" for i in insights)


def test_ceo_service_agency_brain_state():
    """Verify full unified agency brain state aggregation."""
    state = ceo_service.get_agency_brain_state()
    assert "morning_brief" in state
    assert "financials" in state
    assert "company_health" in state
    assert "master_brain_decisions" in state

"""
AI Money Machine OS (AMMOS) v2 - CEO Intelligence & Business OS REST API Router
Exposes endpoints for Morning Briefs, Knowledge Graph Queries, Financial Intelligence, Company Health,
Business Analytics, Predictions, Strategic Decisions, Command Center, and Learning Insights.
"""

from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field

from backend.ceo.models import (
    ExecutiveMorningBrief, KnowledgeGraphQueryResult, FinancialIntelligenceReport,
    CompanyHealthAudit, BusinessAnalyticsReport, PredictionModelResult,
    StrategicCEODecisionRecord, AutomationCommandCenterStatus, LearningIntelligenceInsight,
    CEOUnifiedDashboardData
)
from backend.ceo.executive_brief import executive_brief_engine
from backend.ceo.knowledge_graph import business_knowledge_graph_engine
from backend.ceo.financial_intelligence import financial_intelligence_engine
from backend.ceo.company_health import company_health_engine
from backend.ceo.business_analytics import business_analytics_engine
from backend.ceo.prediction_engine import prediction_engine
from backend.ceo.decision_intelligence import decision_intelligence_engine
from backend.ceo.command_center import automation_command_center_engine
from backend.ceo.learning_intelligence import learning_intelligence_engine

router = APIRouter(prefix="/api/v1/ceo", tags=["CEO Intelligence & Business Operating System"])


# Request Schemas
class GraphQueryRequest(BaseModel):
    query: str = Field(description="Search phrase, e.g. 'FastAPI', 'Acceptance Corp', 'AI Agent'")


# Endpoints

@router.get("/dashboard", response_model=CEOUnifiedDashboardData)
def get_ceo_unified_dashboard():
    """Fetch unified single-screen CEO Intelligence & Business Operating System Dashboard data."""
    brief = executive_brief_engine.get_latest_brief()
    finances = financial_intelligence_engine.get_financial_report()
    health = company_health_engine.run_health_audit()
    analytics = business_analytics_engine.get_analytics()
    preds = prediction_engine.list_predictions()
    decisions = decision_intelligence_engine.list_decisions()
    cmd = automation_command_center_engine.get_command_center_status()
    insights = learning_intelligence_engine.list_insights()

    return CEOUnifiedDashboardData(
        morning_brief=brief,
        financial_report=finances,
        company_health=health,
        business_analytics=analytics,
        predictions=preds,
        master_brain_decisions=decisions,
        command_center_status=cmd,
        learning_insights=insights
    )


@router.get("/morning-brief", response_model=ExecutiveMorningBrief)
def get_executive_morning_brief():
    """Fetch daily Executive Morning Brief."""
    return executive_brief_engine.get_latest_brief()


@router.post("/knowledge-graph/query", response_model=KnowledgeGraphQueryResult)
def query_knowledge_graph(req: GraphQueryRequest):
    """Query relationship intelligence answering 'Where have we seen this before?'."""
    return business_knowledge_graph_engine.query_graph(req.query)


@router.get("/financials", response_model=FinancialIntelligenceReport)
def get_financial_report():
    """Fetch financial intelligence & 3x ARR valuation report."""
    return financial_intelligence_engine.get_financial_report()


@router.get("/health", response_model=CompanyHealthAudit)
def get_company_health():
    """Fetch company operational risk & health audit."""
    return company_health_engine.run_health_audit()


@router.get("/analytics", response_model=BusinessAnalyticsReport)
def get_business_analytics():
    """Fetch business analytics & service margin performance report."""
    return business_analytics_engine.get_analytics()


@router.get("/predictions", response_model=List[PredictionModelResult])
def list_predictions():
    """List predictive revenue & hiring forecasting models."""
    return prediction_engine.list_predictions()


@router.get("/decisions", response_model=List[StrategicCEODecisionRecord])
def list_strategic_decisions():
    """List Master Brain CEO strategic recommendations."""
    return decision_intelligence_engine.list_decisions()


@router.get("/command-center", response_model=AutomationCommandCenterStatus)
def get_command_center_status():
    """Fetch live automation command center status."""
    return automation_command_center_engine.get_command_center_status()


@router.get("/learning-insights", response_model=List[LearningIntelligenceInsight])
def list_learning_insights():
    """List stored business learning insights."""
    return learning_intelligence_engine.list_insights()

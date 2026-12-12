"""
AI Money Machine OS (AMMOS) v2 - CEO Intelligence & Business Operating System Service
High-level application service orchestrating executive briefings, knowledge graph queries, and Master Brain CEO recommendations.
"""

from typing import Dict, Any, List, Optional
import structlog

from backend.ceo.models import CEOUnifiedDashboardData, KnowledgeGraphQueryResult
from backend.ceo.executive_brief import executive_brief_engine
from backend.ceo.knowledge_graph import business_knowledge_graph_engine
from backend.ceo.financial_intelligence import financial_intelligence_engine
from backend.ceo.company_health import company_health_engine
from backend.ceo.business_analytics import business_analytics_engine
from backend.ceo.prediction_engine import prediction_engine
from backend.ceo.decision_intelligence import decision_intelligence_engine
from backend.ceo.command_center import automation_command_center_engine
from backend.ceo.learning_intelligence import learning_intelligence_engine

logger = structlog.get_logger("ammos.services.ceo_service")


class CEOService:
    """Enterprise CEO Intelligence & Agency Operating System Service."""

    def get_agency_brain_state(self) -> Dict[str, Any]:
        """Fetch comprehensive unified agency brain state."""
        brief = executive_brief_engine.get_latest_brief()
        finances = financial_intelligence_engine.get_financial_report()
        health = company_health_engine.run_health_audit()
        analytics = business_analytics_engine.get_analytics()
        preds = prediction_engine.list_predictions()
        decisions = decision_intelligence_engine.list_decisions()
        cmd = automation_command_center_engine.get_command_center_status()
        insights = learning_intelligence_engine.list_insights()

        logger.info(
            "Retrieved Unified CEO Agency Brain State",
            health_score=health.overall_company_health_score,
            mrr_usd=finances.mrr_usd,
            arr_usd=finances.arr_usd,
            valuation_usd=finances.valuation_estimate_usd
        )

        return {
            "morning_brief": brief.model_dump(),
            "financials": finances.model_dump(),
            "company_health": health.model_dump(),
            "analytics": analytics.model_dump(),
            "predictions": [p.model_dump() for p in preds],
            "master_brain_decisions": [d.model_dump() for d in decisions],
            "command_center": cmd.model_dump(),
            "learning_insights": [i.model_dump() for i in insights]
        }

    def query_relationship_intelligence(self, query: str) -> KnowledgeGraphQueryResult:
        """Query business knowledge graph for historical relationship intelligence."""
        return business_knowledge_graph_engine.query_graph(query)


# Singleton Service Instance
ceo_service = CEOService()

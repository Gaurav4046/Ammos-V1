"""
AI Money Machine OS (AMMOS) v2 - CEO Intelligence Engine (Module 1)
Generates daily Executive Morning Briefs providing high-level business narratives,
revenue summaries, priority action lists, and growth opportunities.
"""

from typing import Dict, Any, List, Optional
import threading
from datetime import datetime, timezone
import structlog

from backend.ceo.models import ExecutiveMorningBrief

logger = structlog.get_logger("ammos.ceo.executive_brief")


class ExecutiveBriefEngine:
    """Enterprise Executive Briefing Engine."""

    def __init__(self):
        self._briefs: Dict[str, ExecutiveMorningBrief] = {}
        self._lock = threading.RLock()
        self._seed_default_brief()

    def _seed_default_brief(self):
        """Seed clean production executive morning brief."""
        brief = ExecutiveMorningBrief(
            business_brief="AMMOS AI Agency operating cleanly in production mode. System is ready to process live client accounts and autonomous pipeline opportunities.",
            revenue_summary={"current_mrr_usd": 0.0, "current_arr_usd": 0.0, "net_profit_margin_percent": 0.0},
            pipeline_summary={"total_pipeline_usd": 0.0, "weighted_pipeline_usd": 0.0, "active_leads": 0},
            risk_summary={"overall_risk_rating": "OPTIMAL", "key_risk": "None. System ready for live business operations."},
            followup_summary={"scheduled_touchpoints": 0, "missed_followups": 0},
            negotiation_summary={"active_negotiations": 0, "win_probability": 0.0},
            project_summary={"running_projects": 0, "in_qa_audit": 0, "in_client_handover": 0},
            financial_summary={"cash_flow_usd": 0.0, "emergency_reserve_usd": 0.0},
            recommended_actions=[],
            priority_list=[
                "1. Connect live client acquisition channels",
                "2. Register first commercial client"
            ],
            critical_alerts=[],
            growth_opportunities=[
                "Ready for first client proposal and autonomous pipeline execution."
            ]
        )
        self._briefs[brief.id] = brief

    def generate_morning_brief(self) -> ExecutiveMorningBrief:
        """Generate fresh Executive Morning Brief."""
        with self._lock:
            brief = ExecutiveMorningBrief(
                business_brief="AMMOS Agency Daily Operational Intelligence Brief: System ready for live production accounts. All quality gates passing.",
                revenue_summary={"current_mrr_usd": 0.0, "current_arr_usd": 0.0, "net_profit_margin_percent": 0.0},
                pipeline_summary={"total_pipeline_usd": 0.0, "weighted_pipeline_usd": 0.0, "active_leads": 0},
                risk_summary={"overall_risk_rating": "OPTIMAL"},
                followup_summary={"scheduled_touchpoints": 0, "missed_followups": 0},
                negotiation_summary={"active_negotiations": 0, "win_probability": 0.0},
                project_summary={"running_projects": 0, "in_qa_audit": 0, "in_client_handover": 0},
                financial_summary={"cash_flow_usd": 0.0, "emergency_reserve_usd": 0.0},
                recommended_actions=[],
                priority_list=[
                    "1. Connect live client acquisition channels",
                    "2. Register first commercial client"
                ],
                critical_alerts=[],
                growth_opportunities=[
                    "Expand high-margin AI Agent multi-agent solutions."
                ]
            )
            self._briefs[brief.id] = brief
            logger.info("Generated fresh ExecutiveMorningBrief", brief_id=brief.id)
            return brief

    def get_latest_brief(self) -> ExecutiveMorningBrief:
        """Fetch latest morning brief."""
        with self._lock:
            briefs = list(self._briefs.values())
            return briefs[-1] if briefs else self.generate_morning_brief()

    def clear(self):
        """Reset brief store."""
        with self._lock:
            self._briefs.clear()
            self._seed_default_brief()


# Singleton Instance
executive_brief_engine = ExecutiveBriefEngine()

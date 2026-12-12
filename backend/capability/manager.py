"""
AI Money Machine OS (AMMOS) v2 - Capability Intelligence Manager Orchestrator
Central orchestrator managing registry, learning engine, market intelligence, resource planner,
per-project 12 metrics tracking, and CEO Capability Dashboard generation.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import structlog

from backend.capability.models import (
    CapabilityProfile,
    ProjectCapabilityMetricRecord,
    LearningRecommendation,
    ResourceWorkloadState,
    MarketIntelligenceSummary,
    CEOCapabilityDashboardData,
    LearningStatusEnum
)
from backend.capability.capability_registry import capability_registry
from backend.capability.learning_engine import learning_engine
from backend.capability.market_intelligence import market_intelligence_engine
from backend.capability.resource_planner import resource_planner

logger = structlog.get_logger("ammos.capability.manager")


class CapabilityIntelligenceManager:
    """Central Orchestrator for Capability Intelligence Engine (CIE)."""

    def __init__(self):
        self.registry = capability_registry
        self.learning_engine = learning_engine
        self.market_intelligence = market_intelligence_engine
        self.resource_planner = resource_planner
        self._project_records: Dict[str, ProjectCapabilityMetricRecord] = {}

    def record_project_metrics(
        self,
        project_id: str,
        project_title: str,
        required_capabilities: List[str],
        capability_confidence: float,
        ai_automation_pct: float,
        human_effort_hours: float,
        delivery_time_hours: float,
        profit_usd: float,
        portfolio_value_score: float = 80.0,
        review_value_score: float = 90.0,
        learning_value_score: float = 75.0,
        recurring_revenue_value_score: float = 70.0,
        demand_score: float = 85.0,
        strategic_value_score: float = 85.0
    ) -> ProjectCapabilityMetricRecord:
        """Store complete 12 per-project capability evaluation metrics."""
        record = ProjectCapabilityMetricRecord(
            project_id=project_id,
            project_title=project_title,
            required_capabilities=required_capabilities,
            capability_confidence=capability_confidence,
            ai_automation_pct=ai_automation_pct,
            human_effort_hours=human_effort_hours,
            delivery_time_hours=delivery_time_hours,
            profit_usd=profit_usd,
            portfolio_value_score=portfolio_value_score,
            review_value_score=review_value_score,
            learning_value_score=learning_value_score,
            recurring_revenue_value_score=recurring_revenue_value_score,
            demand_score=demand_score,
            strategic_value_score=strategic_value_score
        )
        self._project_records[project_id] = record
        logger.info("Stored 12 per-project capability metrics", project_id=project_id, title=project_title)
        return record

    def generate_ceo_dashboard(self) -> CEOCapabilityDashboardData:
        """Generate unified CEO Capability Dashboard insights."""
        profiles = self.registry.get_all_profiles()

        # Sort profiles by various criteria
        sorted_by_confidence = sorted(profiles, key=lambda p: p.confidence_score, reverse=True)
        sorted_by_roi = sorted(profiles, key=lambda p: p.profit_generated_usd, reverse=True)

        top_skills = [
            {"name": p.capability_name, "domain": p.domain, "confidence": p.confidence_score, "profit_usd": p.profit_generated_usd}
            for p in sorted_by_confidence[:5]
        ]

        weak_skills = [
            {"name": p.capability_name, "domain": p.domain, "confidence": p.confidence_score, "learning_status": p.learning_status.value}
            for p in sorted_by_confidence if p.confidence_score < 75.0 or p.learning_status in [LearningStatusEnum.LEARNING, LearningStatusEnum.NEEDS_UPGRADE]
        ]

        # Evaluate skills worth learning
        market_summary = self.market_intelligence.analyze_market_trends()
        skills_worth_learning: List[LearningRecommendation] = []

        for trend in market_summary.skill_trends:
            if trend.trend_type in ["EMERGING", "HIGH_PROFIT_NICHE"] or trend.demand_score >= 80.0:
                rec = self.learning_engine.evaluate_learning_opportunity(
                    capability_name=trend.skill_name,
                    market_demand_score=trend.demand_score
                )
                skills_worth_learning.append(rec)

        highest_roi = [
            {"name": p.capability_name, "profit_usd": p.profit_generated_usd, "revenue_usd": p.revenue_generated_usd, "margin_pct": round((p.profit_generated_usd / p.revenue_generated_usd * 100) if p.revenue_generated_usd > 0 else 0, 1)}
            for p in sorted_by_roi[:5]
        ]

        highest_demand = [
            {"name": t.skill_name, "demand_score": t.demand_score, "trend": t.trend_type}
            for t in sorted(market_summary.skill_trends, key=lambda s: s.demand_score, reverse=True)[:5]
        ]

        rev_by_cap = {p.capability_name: p.revenue_generated_usd for p in profiles}
        profit_by_cap = {p.capability_name: p.profit_generated_usd for p in profiles}

        avg_auto_pct = round(sum(p.automation_pct for p in profiles) / len(profiles), 1) if profiles else 85.0
        total_templates = sum(p.templates_available_count for p in profiles)
        total_agents = sum(p.ai_agents_available_count for p in profiles)

        dashboard = CEOCapabilityDashboardData(
            top_skills=top_skills,
            weak_skills=weak_skills,
            skills_worth_learning=skills_worth_learning,
            highest_roi_skills=highest_roi,
            highest_demand_skills=highest_demand,
            revenue_by_capability=rev_by_cap,
            profit_by_capability=profit_by_cap,
            avg_automation_pct=avg_auto_pct,
            total_templates_available=total_templates,
            total_ai_agents_available=total_agents
        )

        logger.debug("Generated CEO Capability Dashboard data", top_skills_count=len(top_skills), templates=total_templates)
        return dashboard


# Singleton Instance
capability_intelligence_manager = CapabilityIntelligenceManager()

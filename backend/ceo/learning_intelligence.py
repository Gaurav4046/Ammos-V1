"""
AI Money Machine OS (AMMOS) v2 - Learning Intelligence Engine (Module 10)
Analyzes successes, failures, rejections, negotiations, and bugs; stores strategic business, architecture, pricing, sales, and delivery improvements.
"""

from typing import Dict, Any, List
import threading
import structlog

from backend.ceo.models import LearningIntelligenceInsight

logger = structlog.get_logger("ammos.ceo.learning_intelligence")


class LearningIntelligenceEngine:
    """Enterprise Learning Intelligence Engine."""

    def __init__(self):
        self._insights: Dict[str, LearningIntelligenceInsight] = {}
        self._lock = threading.RLock()
        self._seed_default_insights()

    def _seed_default_insights(self):
        """Seed initial learning insights."""
        i1 = LearningIntelligenceInsight(
            category="PRICING",
            event_trigger="PROPOSAL_WIN_WITH_DISCOUNT",
            lesson_learned="Client accepted 3.3% discount in exchange for immediate 50% upfront deposit.",
            strategic_recommendations=[
                "Default to including upfront deposit discount incentives in enterprise proposals.",
                "Structure 50% upfront deposit as standard commercial terms."
            ]
        )

        i2 = LearningIntelligenceInsight(
            category="DELIVERY",
            event_trigger="QA_AUDIT_PASSED_FIRST_RUN",
            lesson_learned="Automated FastAPI dependency injection and modular Pydantic schemas reduced QA audit defect rate to 0%.",
            strategic_recommendations=[
                "Enforce modular Pydantic v2 schemas across all new domain engines.",
                "Maintain 100% test coverage quality gate requirement."
            ]
        )

        self._insights[i1.id] = i1
        self._insights[i2.id] = i2

    def list_insights(self) -> List[LearningIntelligenceInsight]:
        """List stored learning insights."""
        with self._lock:
            return list(self._insights.values())

    def clear(self):
        """Reset insights store."""
        with self._lock:
            self._insights.clear()
            self._seed_default_insights()


# Singleton Instance
learning_intelligence_engine = LearningIntelligenceEngine()

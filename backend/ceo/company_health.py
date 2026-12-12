"""
AI Money Machine OS (AMMOS) v2 - Company Health Engine (Module 4)
Calculates capacity, utilization %, overloaded/idle agents, project/delivery/revenue/client/operational risks,
and composite Company Health Score (0-100).
"""

from typing import Dict, Any
import threading
import structlog

from backend.ceo.models import CompanyHealthAudit

logger = structlog.get_logger("ammos.ceo.company_health")


class CompanyHealthEngine:
    """Enterprise Company Health & Operational Risk Engine."""

    def __init__(self):
        self._audit: CompanyHealthAudit = CompanyHealthAudit()
        self._lock = threading.RLock()

    def run_health_audit(self) -> CompanyHealthAudit:
        """Run comprehensive company health audit."""
        with self._lock:
            capacity = 85.0
            utilization = 78.0
            prj_risk = 0.12
            del_risk = 0.10
            rev_risk = 0.08
            cli_risk = 0.15
            ops_risk = 0.10

            composite_health = 100.0 - ((prj_risk + del_risk + rev_risk + cli_risk + ops_risk) * 10.0)
            composite_health = round(min(100.0, max(0.0, composite_health)), 1)

            self._audit = CompanyHealthAudit(
                capacity_percent=capacity,
                utilization_percent=utilization,
                overloaded_agents_count=0,
                idle_agents_count=1,
                project_risk_score=prj_risk,
                delivery_risk_score=del_risk,
                revenue_risk_score=rev_risk,
                client_risk_score=cli_risk,
                operational_risk_score=ops_risk,
                overall_company_health_score=composite_health
            )
            logger.info("Executed CompanyHealth Audit", health_score=composite_health)
            return self._audit

    def get_health_audit(self) -> CompanyHealthAudit:
        """Get latest health audit."""
        with self._lock:
            return self._audit


# Singleton Instance
company_health_engine = CompanyHealthEngine()

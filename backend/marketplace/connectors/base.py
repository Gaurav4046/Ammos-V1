"""
AI Money Machine OS (AMMOS) v2 - Wave 6 Base Marketplace Connector Interface
Defines the clean abstract connector interface. All 17 connectors inherit from this base class.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import time
import structlog

from backend.marketplace.models import (
    NormalizedOpportunity,
    ConnectorConfig,
    ConnectorStatus
)

logger = structlog.get_logger("ammos.marketplace.connector.base")


class BaseMarketplaceConnector(ABC):
    """
    Abstract Base Class for all Marketplace Connectors.
    Enforces clean abstraction. Every connector returns exactly one list of NormalizedOpportunity items.
    Platform-specific fields are strictly encapsulated within the connector.
    """

    def __init__(self, config: Optional[ConnectorConfig] = None):
        self.config = config or ConnectorConfig(
            connector_id=self.connector_id,
            name=self.connector_name,
            source_type=self.source_type
        )
        self.status = ConnectorStatus(
            connector_id=self.config.connector_id,
            name=self.config.name,
            enabled=self.config.enabled
        )

    @property
    @abstractmethod
    def connector_id(self) -> str:
        """Unique string identifier for connector (e.g. 'upwork', 'freelancer')."""
        pass

    @property
    @abstractmethod
    def connector_name(self) -> str:
        """Human-readable connector name."""
        pass

    @property
    def source_type(self) -> str:
        """Channel type (API, SCRAPER, RSS, FILE, MANUAL)."""
        return "API"

    @abstractmethod
    async def fetch_opportunities(self) -> List[NormalizedOpportunity]:
        """
        Fetch opportunities from marketplace source and normalize them.
        Returns List of NormalizedOpportunity objects.
        """
        pass

    async def run(self) -> List[NormalizedOpportunity]:
        """Execute connector run with timing, metrics, and exception boundary."""
        if not self.config.enabled:
            logger.debug("Connector disabled, skipping run", connector_id=self.connector_id)
            return []

        start_time = time.time()
        self.status.last_run_at = datetime.now(timezone.utc).isoformat()
        self.status.health_status = "HEALTHY"
        self.status.last_error = None

        try:
            results = await self.fetch_opportunities()
            latency_ms = round((time.time() - start_time) * 1000.0, 2)

            self.status.successful_runs += 1
            self.status.total_opportunities_discovered += len(results)
            self.status.avg_latency_ms = round(
                ((self.status.avg_latency_ms * (self.status.successful_runs - 1)) + latency_ms) / self.status.successful_runs, 2
            )
            if self.status.health_status not in ("NOT_CONFIGURED", "DEGRADED"):
                self.status.health_status = "HEALTHY"
                self.status.last_error = None

            logger.info("Connector run completed", connector_id=self.connector_id, count=len(results), latency_ms=latency_ms)
            return results

        except Exception as exc:
            self.status.failed_runs += 1
            self.status.health_status = "DEGRADED" if self.status.successful_runs > 0 else "UNHEALTHY"
            self.status.last_error = str(exc)
            logger.error("Connector run failed", connector_id=self.connector_id, error=str(exc))
            raise exc

    def health_check(self) -> bool:
        """Check connector operational readiness."""
        return self.config.enabled and self.status.health_status != "UNHEALTHY"

    def get_diagnostics(self) -> Dict[str, Any]:
        """Return diagnostic metrics payload for connector."""
        return {
            "connector_id": self.connector_id,
            "name": self.connector_name,
            "source_type": self.source_type,
            "enabled": self.config.enabled,
            "health_status": self.status.health_status,
            "last_run_at": self.status.last_run_at,
            "total_discovered": self.status.total_opportunities_discovered,
            "successful_runs": self.status.successful_runs,
            "failed_runs": self.status.failed_runs,
            "avg_latency_ms": self.status.avg_latency_ms,
            "last_error": self.status.last_error
        }

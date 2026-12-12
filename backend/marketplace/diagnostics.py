"""
AI Money Machine OS (AMMOS) v2 - Wave 6 Connector Diagnostics Engine
Aggregates performance diagnostics, latencies, success/failure ratios, and error traces across all connectors.
"""

from typing import Dict, Any, List
import structlog

from backend.marketplace.registry import connector_registry, ConnectorRegistry

logger = structlog.get_logger("ammos.marketplace.diagnostics")


class ConnectorDiagnostics:
    """Provides comprehensive diagnostic metrics across marketplace connectors."""

    def __init__(self, registry: ConnectorRegistry = None):
        self.registry = registry or connector_registry

    def get_full_diagnostics(self) -> Dict[str, Any]:
        """Aggregate diagnostic report across all 17 registered connectors."""
        connectors = self.registry.get_all_connectors()

        total_connectors = len(connectors)
        enabled_count = sum(1 for c in connectors if c.config.enabled)
        healthy_count = sum(1 for c in connectors if c.status.health_status == "HEALTHY")
        total_discovered = sum(c.status.total_opportunities_discovered for c in connectors)

        connector_details = [c.get_diagnostics() for c in connectors]

        return {
            "total_connectors": total_connectors,
            "enabled_connectors": enabled_count,
            "healthy_connectors": healthy_count,
            "total_opportunities_discovered": total_discovered,
            "connector_matrix": connector_details
        }

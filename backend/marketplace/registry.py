"""
AI Money Machine OS (AMMOS) v2 - Wave 6 Connector Registry
Manages registration, lookup, configuration, enablement, and status tracking for all 17 marketplace connectors.
"""

from typing import Dict, Any, List, Optional, Type
import threading
import structlog

from backend.marketplace.connectors.base import BaseMarketplaceConnector
from backend.marketplace.connectors import ALL_CONNECTORS
from backend.marketplace.models import ConnectorStatus, ConnectorConfig

logger = structlog.get_logger("ammos.marketplace.registry")


class ConnectorRegistry:
    """Registry maintaining active marketplace connector instances and configuration states."""

    def __init__(self):
        self._connectors: Dict[str, BaseMarketplaceConnector] = {}
        self._lock = threading.RLock()
        self._register_default_connectors()

    def _register_default_connectors(self):
        """Instantiate and register all 17 default marketplace connectors."""
        for conn_cls in ALL_CONNECTORS:
            instance = conn_cls()
            self._connectors[instance.connector_id] = instance
        logger.info("Registered all default connectors into registry", count=len(self._connectors))

    def register_connector(self, connector: BaseMarketplaceConnector) -> None:
        """Register or override a connector instance."""
        with self._lock:
            self._connectors[connector.connector_id] = connector
            logger.info("Registered custom connector", connector_id=connector.connector_id)

    def get_connector(self, connector_id: str) -> Optional[BaseMarketplaceConnector]:
        """Fetch connector instance by ID."""
        with self._lock:
            return self._connectors.get(connector_id)

    def get_all_connectors(self) -> List[BaseMarketplaceConnector]:
        """Return list of all registered connector instances."""
        with self._lock:
            return list(self._connectors.values())

    def get_enabled_connectors(self) -> List[BaseMarketplaceConnector]:
        """Return list of all enabled connector instances."""
        with self._lock:
            return [c for c in self._connectors.values() if c.config.enabled]

    def enable_connector(self, connector_id: str) -> bool:
        """Enable polling for a specific connector."""
        with self._lock:
            conn = self._connectors.get(connector_id)
            if conn:
                conn.config.enabled = True
                conn.status.enabled = True
                logger.info("Enabled connector", connector_id=connector_id)
                return True
            return False

    def disable_connector(self, connector_id: str) -> bool:
        """Disable polling for a specific connector."""
        with self._lock:
            conn = self._connectors.get(connector_id)
            if conn:
                conn.config.enabled = False
                conn.status.enabled = False
                logger.info("Disabled connector", connector_id=connector_id)
                return True
            return False

    def get_statuses(self) -> List[ConnectorStatus]:
        """Return list of status snapshots for all registered connectors."""
        with self._lock:
            return [c.status for c in self._connectors.values()]


# Global Singleton Registry
connector_registry = ConnectorRegistry()

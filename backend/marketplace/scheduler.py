"""
AI Money Machine OS (AMMOS) v2 - Wave 6 Marketplace Scheduler
Manages background polling loops, manual trigger executions, retry policies, and request timeouts.
"""

from typing import Dict, Any, List, Optional
import asyncio
import structlog

from backend.marketplace.registry import connector_registry, ConnectorRegistry
from backend.marketplace.connectors.base import BaseMarketplaceConnector
from backend.marketplace.models import NormalizedOpportunity

logger = structlog.get_logger("ammos.marketplace.scheduler")


class MarketplaceScheduler:
    """Orchestrates scheduled background polling and manual refresh triggers across connectors."""

    def __init__(self, registry: Optional[ConnectorRegistry] = None):
        self.registry = registry or connector_registry
        self._running: bool = False
        self._polling_task: Optional[asyncio.Task] = None

    async def start(self) -> None:
        """Start scheduler background polling loop."""
        self._running = True
        logger.info("MarketplaceScheduler active")

    async def stop(self) -> None:
        """Stop scheduler background polling loop."""
        self._running = False
        if self._polling_task and not self._polling_task.done():
            self._polling_task.cancel()
        logger.info("MarketplaceScheduler stopped")

    async def run_single_connector(self, connector_id: str) -> List[NormalizedOpportunity]:
        """Execute a single connector with timeout and retry policy."""
        conn = self.registry.get_connector(connector_id)
        if not conn:
            logger.warning("Connector not found in registry", connector_id=connector_id)
            return []

        timeout = conn.config.timeout_seconds
        max_retries = conn.config.max_retries

        for attempt in range(1, max_retries + 1):
            try:
                # Wrap execution in timeout boundary
                results = await asyncio.wait_for(conn.run(), timeout=timeout)
                return results
            except asyncio.TimeoutError:
                logger.warning("Connector run timed out", connector_id=connector_id, attempt=attempt, timeout=timeout)
                if attempt == max_retries:
                    raise Exception(f"Connector {connector_id} timed out after {max_retries} attempts.")
            except Exception as exc:
                logger.warning("Connector run encountered error", connector_id=connector_id, attempt=attempt, error=str(exc))
                if attempt == max_retries:
                    raise exc

        return []

    async def run_all_enabled_connectors(self) -> List[NormalizedOpportunity]:
        """Run all enabled connectors concurrently and collect all discovered leads."""
        enabled = self.registry.get_enabled_connectors()
        logger.info("Triggering refresh across enabled connectors", count=len(enabled))

        tasks = [self.run_single_connector(c.connector_id) for c in enabled]
        results_list = await asyncio.gather(*tasks, return_exceptions=True)

        all_leads = []
        for conn, res in zip(enabled, results_list):
            if isinstance(res, list):
                all_leads.extend(res)
            else:
                logger.error("Connector run returned error during bulk run", connector_id=conn.connector_id, error=str(res))

        logger.info("Bulk refresh completed across connectors", total_discovered=len(all_leads))
        return all_leads

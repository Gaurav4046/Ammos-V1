"""
AMMOS v2 - Upwork Marketplace Connector
"""

from typing import List, Dict, Any
from datetime import datetime, timezone
import structlog

from backend.marketplace.connectors.base import BaseMarketplaceConnector
from backend.marketplace.models import NormalizedOpportunity

logger = structlog.get_logger("ammos.marketplace.connector.upwork")


class UpworkConnector(BaseMarketplaceConnector):
    """Connector interface for Upwork job postings."""

    @property
    def connector_id(self) -> str:
        return "upwork"

    @property
    def connector_name(self) -> str:
        return "Upwork Freelance Marketplace"

    @property
    def source_type(self) -> str:
        return "API"

    async def fetch_opportunities(self) -> List[NormalizedOpportunity]:
        """Return empty list with explicit NOT_CONFIGURED status until official API credentials are supplied."""
        self.status.health_status = "NOT_CONFIGURED"
        self.status.last_error = "NOT_CONFIGURED: Official Upwork API credentials are missing; synthetic leads disabled."
        logger.info("Upwork connector skipped (NOT_CONFIGURED)")
        return []

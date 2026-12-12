"""
AMMOS v2 - Freelancer.com Marketplace Connector
"""

from typing import List
from datetime import datetime, timezone
import structlog

from backend.marketplace.connectors.base import BaseMarketplaceConnector
from backend.marketplace.models import NormalizedOpportunity

logger = structlog.get_logger("ammos.marketplace.connector.freelancer")


class FreelancerConnector(BaseMarketplaceConnector):
    """Connector interface for Freelancer.com projects."""

    @property
    def connector_id(self) -> str:
        return "freelancer"

    @property
    def connector_name(self) -> str:
        return "Freelancer.com Platform"

    @property
    def source_type(self) -> str:
        return "API"

    async def fetch_opportunities(self) -> List[NormalizedOpportunity]:
        """Return empty list with explicit NOT_CONFIGURED status until official API credentials are supplied."""
        self.status.health_status = "NOT_CONFIGURED"
        self.status.last_error = "NOT_CONFIGURED: Official Freelancer.com API credentials are missing; synthetic leads disabled."
        logger.info("Freelancer connector skipped (NOT_CONFIGURED)")
        return []

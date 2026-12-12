"""
AMMOS v2 - Wellfound Marketplace Connector
"""

from typing import List
from backend.marketplace.connectors.base import BaseMarketplaceConnector
from backend.marketplace.models import NormalizedOpportunity


class WellfoundConnector(BaseMarketplaceConnector):
    """Connector interface for Wellfound (AngelList) startup contract jobs."""

    @property
    def connector_id(self) -> str:
        return "wellfound"

    @property
    def connector_name(self) -> str:
        return "Wellfound Startup Marketplace"

    @property
    def source_type(self) -> str:
        return "API"

    async def fetch_opportunities(self) -> List[NormalizedOpportunity]:
        self.status.health_status = "NOT_CONFIGURED"
        self.status.last_error = "NOT_CONFIGURED: Official Wellfound API credentials missing; synthetic leads disabled."
        return []

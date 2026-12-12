"""
AMMOS v2 - Indeed Jobs Connector
"""

from typing import List
from backend.marketplace.connectors.base import BaseMarketplaceConnector
from backend.marketplace.models import NormalizedOpportunity


class IndeedConnector(BaseMarketplaceConnector):
    """Connector interface for Indeed Jobs."""

    @property
    def connector_id(self) -> str:
        return "indeed"

    @property
    def connector_name(self) -> str:
        return "Indeed Jobs Marketplace"

    @property
    def source_type(self) -> str:
        return "API"

    async def fetch_opportunities(self) -> List[NormalizedOpportunity]:
        self.status.health_status = "NOT_CONFIGURED"
        self.status.last_error = "NOT_CONFIGURED: Official Indeed Publisher API credentials missing; synthetic leads disabled."
        return []

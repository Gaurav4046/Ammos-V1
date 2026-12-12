"""
AMMOS v2 - Guru Marketplace Connector
"""

from typing import List
from backend.marketplace.connectors.base import BaseMarketplaceConnector
from backend.marketplace.models import NormalizedOpportunity


class GuruConnector(BaseMarketplaceConnector):
    """Connector interface for Guru.com projects."""

    @property
    def connector_id(self) -> str:
        return "guru"

    @property
    def connector_name(self) -> str:
        return "Guru.com Marketplace"

    @property
    def source_type(self) -> str:
        return "API"

    async def fetch_opportunities(self) -> List[NormalizedOpportunity]:
        self.status.health_status = "NOT_CONFIGURED"
        self.status.last_error = "NOT_CONFIGURED: Official Guru API credentials missing; synthetic leads disabled."
        return []

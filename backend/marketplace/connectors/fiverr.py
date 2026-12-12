"""
AMMOS v2 - Fiverr Marketplace Connector
"""

from typing import List
from datetime import datetime, timezone
from backend.marketplace.connectors.base import BaseMarketplaceConnector
from backend.marketplace.models import NormalizedOpportunity


class FiverrConnector(BaseMarketplaceConnector):
    """Connector interface for Fiverr buyer requests."""

    @property
    def connector_id(self) -> str:
        return "fiverr"

    @property
    def connector_name(self) -> str:
        return "Fiverr Buyer Requests"

    @property
    def source_type(self) -> str:
        return "API"

    async def fetch_opportunities(self) -> List[NormalizedOpportunity]:
        self.status.health_status = "NOT_CONFIGURED"
        self.status.last_error = "NOT_CONFIGURED: Official Fiverr API credentials missing; synthetic leads disabled."
        return []

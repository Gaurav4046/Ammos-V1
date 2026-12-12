"""
AMMOS v2 - Google Search Lead Connector
"""

from typing import List
from backend.marketplace.connectors.base import BaseMarketplaceConnector
from backend.marketplace.models import NormalizedOpportunity


class GoogleSearchConnector(BaseMarketplaceConnector):
    """Connector interface for Google Search Lead Discovery."""

    @property
    def connector_id(self) -> str:
        return "google_search"

    @property
    def connector_name(self) -> str:
        return "Google Search Lead Engine"

    @property
    def source_type(self) -> str:
        return "SCRAPER"

    async def fetch_opportunities(self) -> List[NormalizedOpportunity]:
        self.status.health_status = "NOT_CONFIGURED"
        self.status.last_error = "NOT_CONFIGURED: Custom Search API key missing; synthetic leads disabled."
        return []

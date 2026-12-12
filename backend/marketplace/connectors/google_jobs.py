"""
AMMOS v2 - Google Jobs Connector
"""

from typing import List
from backend.marketplace.connectors.base import BaseMarketplaceConnector
from backend.marketplace.models import NormalizedOpportunity


class GoogleJobsConnector(BaseMarketplaceConnector):
    """Connector interface for Google Jobs Search API."""

    @property
    def connector_id(self) -> str:
        return "google_jobs"

    @property
    def connector_name(self) -> str:
        return "Google Jobs Search"

    @property
    def source_type(self) -> str:
        return "API"

    async def fetch_opportunities(self) -> List[NormalizedOpportunity]:
        self.status.health_status = "NOT_CONFIGURED"
        self.status.last_error = "NOT_CONFIGURED: Google Jobs search provider credentials missing; synthetic leads disabled."
        return []

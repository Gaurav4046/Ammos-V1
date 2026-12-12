"""
AMMOS v2 - LinkedIn Jobs Connector
"""

from typing import List
from backend.marketplace.connectors.base import BaseMarketplaceConnector
from backend.marketplace.models import NormalizedOpportunity


class LinkedInJobsConnector(BaseMarketplaceConnector):
    """Connector interface for LinkedIn Jobs."""

    @property
    def connector_id(self) -> str:
        return "linkedin_jobs"

    @property
    def connector_name(self) -> str:
        return "LinkedIn Jobs Platform"

    @property
    def source_type(self) -> str:
        return "API"

    async def fetch_opportunities(self) -> List[NormalizedOpportunity]:
        self.status.health_status = "NOT_CONFIGURED"
        self.status.last_error = "NOT_CONFIGURED: Official LinkedIn Jobs API credentials missing; synthetic leads disabled."
        return []

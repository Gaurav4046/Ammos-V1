"""
AMMOS v2 - PeoplePerHour Marketplace Connector
"""

from typing import List
from backend.marketplace.connectors.base import BaseMarketplaceConnector
from backend.marketplace.models import NormalizedOpportunity


class PeoplePerHourConnector(BaseMarketplaceConnector):
    """Connector interface for PeoplePerHour projects."""

    @property
    def connector_id(self) -> str:
        return "peopleperhour"

    @property
    def connector_name(self) -> str:
        return "PeoplePerHour Platform"

    @property
    def source_type(self) -> str:
        return "API"

    async def fetch_opportunities(self) -> List[NormalizedOpportunity]:
        self.status.health_status = "NOT_CONFIGURED"
        self.status.last_error = "NOT_CONFIGURED: Official PeoplePerHour API credentials missing; synthetic leads disabled."
        return []

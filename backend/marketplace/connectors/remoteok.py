"""
AMMOS v2 - Real RemoteOK Marketplace Connector
Uses httpx to fetch live job opportunities from RemoteOK API endpoint (https://remoteok.com/api).
"""

from typing import List
import httpx
import structlog

from backend.marketplace.connectors.base import BaseMarketplaceConnector
from backend.marketplace.models import NormalizedOpportunity

logger = structlog.get_logger("ammos.marketplace.connector.remoteok")


class RemoteOKConnector(BaseMarketplaceConnector):
    """Real RemoteOK Connector using httpx client."""

    API_URL = "https://remoteok.com/api"

    @property
    def connector_id(self) -> str:
        return "remoteok"

    @property
    def connector_name(self) -> str:
        return "Real RemoteOK Job Board Connector"

    @property
    def source_type(self) -> str:
        return "API"

    async def fetch_opportunities(self) -> List[NormalizedOpportunity]:
        results = []
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AMMOS/2.0 RevenueOS Reader"}

        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
            try:
                response = await client.get(self.API_URL, headers=headers)
                if response.status_code == 200:
                    jobs = response.json()
                    if isinstance(jobs, list):
                        for job in jobs[1:6]:  # Skip first element (legal notice)
                            if isinstance(job, dict):
                                title = job.get("position") or job.get("slug") or "Remote Developer"
                                desc = job.get("description") or title
                                tags = job.get("tags") or ["Python", "Remote"]
                                budget_min = float(job.get("salary_min") or 3000.0)

                                results.append(
                                    NormalizedOpportunity(
                                        source=self.source_type,
                                        provider=self.connector_id,
                                        title=title[:120],
                                        description=desc[:500],
                                        budget=budget_min,
                                        skills=tags[:4],
                                        category="PYTHON_AUTOMATION",
                                        raw_metadata={"job_id": job.get("id"), "url": job.get("url")},
                                        normalized_metadata={"connector": self.connector_id, "fetched_live": True}
                                    )
                                )
            except Exception as exc:
                self.status.health_status = "DEGRADED"
                self.status.last_error = f"Live RemoteOK API fetch failed: {exc}"
                logger.warning("Live RemoteOK API fetch failed; returning no invented leads", error=str(exc))

        return results

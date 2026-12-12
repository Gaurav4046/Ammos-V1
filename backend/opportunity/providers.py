"""
AI Money Machine OS (AMMOS) v2 - Wave 2 Opportunity Provider Abstraction Layer
Defines abstract provider interfaces and mock implementations for Etsy, Upwork, Gumroad, and Scrapers.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
import random
import structlog

from backend.opportunity.models import OpportunityCreateSchema

logger = structlog.get_logger("ammos.opportunity.providers")


class IOpportunityProvider(ABC):
    """Abstract Base Class for all Opportunity Data Providers."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return unique provider identifier."""
        pass

    @property
    @abstractmethod
    def source_type(self) -> str:
        """Return source mechanism type (e.g. RSS, API, SCRAPER)."""
        pass

    @abstractmethod
    async def fetch_opportunities(self) -> List[OpportunityCreateSchema]:
        """Fetch or generate raw opportunities from the provider source."""
        pass

    @abstractmethod
    def get_status(self) -> Dict[str, Any]:
        """Return provider health and sync status."""
        pass


class MockEtsyProvider(IOpportunityProvider):
    """Mock Provider simulating Etsy Marketplace digital product feeds."""

    def __init__(self):
        self._enabled = True
        self._total_fetched = 0

    @property
    def provider_name(self) -> str:
        return "etsy_mock"

    @property
    def source_type(self) -> str:
        return "API"

    async def fetch_opportunities(self) -> List[OpportunityCreateSchema]:
        samples = [
            OpportunityCreateSchema(
                source=self.source_type,
                provider=self.provider_name,
                title="Hyperlinked Digital Planner 2026 Template",
                description="High demand for GoodNotes interactive digital planner templates with dark mode aesthetics.",
                category="DIGITAL_PRODUCTS",
                required_skills=["graphic_design", "pdf_hyperlinking", "canva_templates"],
                estimated_budget=1200.0,
                metadata={"marketplace": "Etsy", "demand_score": 88, "niche": "Printables"}
            ),
            OpportunityCreateSchema(
                source=self.source_type,
                provider=self.provider_name,
                title="Printable Small Business Invoice & Receipt Bundle",
                description="Customizable Canva & Illustrator invoice templates for Etsy sellers.",
                category="DIGITAL_PRODUCTS",
                required_skills=["graphic_design", "canva_templates"],
                estimated_budget=800.0,
                metadata={"marketplace": "Etsy", "demand_score": 75, "niche": "Stationery"}
            )
        ]
        self._total_fetched += len(samples)
        logger.info("MockEtsyProvider fetched opportunities", count=len(samples))
        return samples

    def get_status(self) -> Dict[str, Any]:
        return {
            "provider_name": self.provider_name,
            "status": "HEALTHY" if self._enabled else "DISABLED",
            "total_fetched": self._total_fetched
        }


class MockUpworkProvider(IOpportunityProvider):
    """Mock Provider simulating Upwork Freelance Job Feeds."""

    def __init__(self):
        self._enabled = True
        self._total_fetched = 0

    @property
    def provider_name(self) -> str:
        return "upwork_mock"

    @property
    def source_type(self) -> str:
        return "RSS"

    async def fetch_opportunities(self) -> List[OpportunityCreateSchema]:
        samples = [
            OpportunityCreateSchema(
                source=self.source_type,
                provider=self.provider_name,
                title="FastAPI & React Agency Landing Page Architecture",
                description="Build a high-converting agency landing page with FastAPI backend, Next.js frontend, and Stripe integration.",
                category="WEB_DEVELOPMENT",
                required_skills=["python", "fastapi", "react", "nextjs", "stripe"],
                estimated_budget=3500.0,
                metadata={"client_rating": 4.9, "payment_verified": True, "location": "USA"}
            ),
            OpportunityCreateSchema(
                source=self.source_type,
                provider=self.provider_name,
                title="Python Web Scraping & Lead Generator Bot",
                description="Build a background worker bot that extracts business leads from public directory sites.",
                category="PYTHON_AUTOMATION",
                required_skills=["python", "asyncio", "playwright", "beautifulsoup"],
                estimated_budget=1500.0,
                metadata={"client_rating": 4.7, "payment_verified": True, "location": "UK"}
            )
        ]
        self._total_fetched += len(samples)
        logger.info("MockUpworkProvider fetched opportunities", count=len(samples))
        return samples

    def get_status(self) -> Dict[str, Any]:
        return {
            "provider_name": self.provider_name,
            "status": "HEALTHY" if self._enabled else "DISABLED",
            "total_fetched": self._total_fetched
        }


class MockGumroadProvider(IOpportunityProvider):
    """Mock Provider simulating Gumroad Digital Store Trending Products."""

    def __init__(self):
        self._enabled = True
        self._total_fetched = 0

    @property
    def provider_name(self) -> str:
        return "gumroad_mock"

    @property
    def source_type(self) -> str:
        return "API"

    async def fetch_opportunities(self) -> List[OpportunityCreateSchema]:
        samples = [
            OpportunityCreateSchema(
                source=self.source_type,
                provider=self.provider_name,
                title="AI Agent Prompt Engineering Playbook & Kit",
                description="Curated collection of production-grade AI prompts and workflows for software agency leads.",
                category="AI_CONTENT",
                required_skills=["prompt_engineering", "markdown", "copywriting"],
                estimated_budget=2000.0,
                metadata={"conversion_rate": 0.08, "sales_volume": 450}
            )
        ]
        self._total_fetched += len(samples)
        logger.info("MockGumroadProvider fetched opportunities", count=len(samples))
        return samples

    def get_status(self) -> Dict[str, Any]:
        return {
            "provider_name": self.provider_name,
            "status": "HEALTHY" if self._enabled else "DISABLED",
            "total_fetched": self._total_fetched
        }


class MockWebScraperProvider(IOpportunityProvider):
    """Mock Provider simulating Web Scraping Connectors."""

    def __init__(self):
        self._enabled = True
        self._total_fetched = 0

    @property
    def provider_name(self) -> str:
        return "web_scraper_mock"

    @property
    def source_type(self) -> str:
        return "SCRAPER"

    async def fetch_opportunities(self) -> List[OpportunityCreateSchema]:
        samples = [
            OpportunityCreateSchema(
                source=self.source_type,
                provider=self.provider_name,
                title="E-commerce Competitor Price Monitoring Dashboard",
                description="Scrape e-commerce store listings daily and send price change alerts to Telegram channel.",
                category="WEB_DEVELOPMENT",
                required_skills=["python", "scraping", "telegram_bot", "sqlite"],
                estimated_budget=2200.0,
                metadata={"target_sites": 5, "frequency": "daily"}
            )
        ]
        self._total_fetched += len(samples)
        logger.info("MockWebScraperProvider fetched opportunities", count=len(samples))
        return samples

    def get_status(self) -> Dict[str, Any]:
        return {
            "provider_name": self.provider_name,
            "status": "HEALTHY" if self._enabled else "DISABLED",
            "total_fetched": self._total_fetched
        }

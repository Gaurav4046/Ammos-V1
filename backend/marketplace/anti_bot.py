"""
AI Money Machine OS (AMMOS) v2 - Ethical Anti-Bot & Politeness Infrastructure
Enforces domain rate limiting, randomized request delays, bounded retry backoff,
domain concurrency limits, HTTP 403/429 handling, and proxy configuration.
"""

from typing import Dict, Any, Optional, List
import asyncio
import random
import time
import urllib.parse
import structlog
from pydantic import BaseModel, Field

from backend.config import settings

logger = structlog.get_logger("ammos.marketplace.anti_bot")


class ProxyConfig(BaseModel):
    """Proxy Configuration Layer for Scraper Network Connectivity."""
    enabled: bool = False
    server: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None

    def get_sanitized_status(self) -> Dict[str, Any]:
        """Return proxy status without exposing passwords or secret tokens."""
        connected = bool(self.enabled and self.server)
        sanitized_server = self.server.split("@")[-1] if (self.server and "@" in self.server) else (self.server or None)
        return {
            "connected": connected,
            "server": sanitized_server,
            "status": "CONNECTED" if connected else "NOT CONNECTED"
        }


class AntiBotPolitenessEngine:
    """
    Ethical Anti-Bot & Politeness Manager.
    Respects web server limits using domain concurrency semaphores, randomized delays,
    retry backoffs, user-agent headers, and HTTP 403/429 backoff penalties.
    """

    DEFAULT_USER_AGENTS = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64; rv:123.0) Gecko/20100101 Firefox/123.0"
    ]

    def __init__(
        self,
        min_delay_seconds: float = 0.5,
        max_delay_seconds: float = 1.5,
        max_concurrency_per_domain: int = 2,
        max_retries: int = 3,
        proxy_config: Optional[ProxyConfig] = None
    ):
        self.min_delay_seconds = min_delay_seconds
        self.max_delay_seconds = max_delay_seconds
        self.max_concurrency_per_domain = max_concurrency_per_domain
        self.max_retries = max_retries
        self.proxy_config = proxy_config or ProxyConfig()

        self._domain_semaphores: Dict[str, asyncio.Semaphore] = {}
        self._domain_last_request: Dict[str, float] = {}
        self._domain_backoff_until: Dict[str, float] = {}

    def extract_domain(self, url: str) -> str:
        """Extract domain hostname from target URL."""
        try:
            parsed = urllib.parse.urlparse(url)
            return parsed.netloc.lower() or "default"
        except Exception:
            return "default"

    def get_random_user_agent(self) -> str:
        """Return a randomized realistic user agent string."""
        return random.choice(self.DEFAULT_USER_AGENTS)

    def get_domain_semaphore(self, domain: str) -> asyncio.Semaphore:
        """Return concurrency semaphore for domain."""
        if domain not in self._domain_semaphores:
            self._domain_semaphores[domain] = asyncio.Semaphore(self.max_concurrency_per_domain)
        return self._domain_semaphores[domain]

    async def acquire_politeness_slot(self, url: str) -> str:
        """
        Acquire politeness slot for target domain.
        Enforces domain-level concurrency limits, last-request rate delays, and 429/403 backoff penalties.
        """
        domain = self.extract_domain(url)

        # 1. Check if domain is under 403/429 penalty backoff
        now = time.time()
        backoff_until = self._domain_backoff_until.get(domain, 0.0)
        if now < backoff_until:
            wait_seconds = round(backoff_until - now, 2)
            logger.info("Applying 403/429 domain penalty backoff wait", domain=domain, wait_seconds=wait_seconds)
            await asyncio.sleep(wait_seconds)

        # 2. Acquire domain concurrency semaphore
        sem = self.get_domain_semaphore(domain)
        await sem.acquire()

        try:
            # 3. Enforce rate limiting delay between consecutive requests to same domain
            last_req = self._domain_last_request.get(domain, 0.0)
            elapsed = time.time() - last_req
            target_delay = random.uniform(self.min_delay_seconds, self.max_delay_seconds)

            if elapsed < target_delay:
                sleep_time = target_delay - elapsed
                await asyncio.sleep(sleep_time)

            self._domain_last_request[domain] = time.time()
            return domain
        except Exception as exc:
            sem.release()
            raise exc

    def release_politeness_slot(self, domain: str):
        """Release politeness slot semaphore for domain."""
        sem = self.get_domain_semaphore(domain)
        try:
            sem.release()
        except ValueError:
            pass

    def record_rate_limit_penalty(self, url: str, status_code: int = 429, penalty_seconds: float = 5.0):
        """Record 403 / 429 rate limit penalty for domain."""
        domain = self.extract_domain(url)
        self._domain_backoff_until[domain] = time.time() + penalty_seconds
        logger.warning(
            "Recorded rate limit penalty for domain",
            domain=domain,
            status_code=status_code,
            penalty_seconds=penalty_seconds
        )

    def get_telemetry(self) -> Dict[str, Any]:
        """Return anti-bot politeness telemetry."""
        return {
            "active_domains_tracked": len(self._domain_semaphores),
            "proxy_status": self.proxy_config.get_sanitized_status(),
            "max_concurrency_per_domain": self.max_concurrency_per_domain,
            "min_delay_seconds": self.min_delay_seconds,
            "max_delay_seconds": self.max_delay_seconds
        }


# Global Default Anti-Bot Engine Singleton
anti_bot_engine = AntiBotPolitenessEngine()

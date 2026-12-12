"""
YDB AI Agency OS — Production API Rate Limiting Middleware
Enforces request rate limits across REST endpoints to prevent brute-force attacks and abuse.
"""

import time
from typing import Dict, Tuple
from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from backend.logging import logger


class SimpleRateLimiterMiddleware(BaseHTTPMiddleware):
    """Bounded in-memory sliding-window rate limiter middleware."""

    MAX_TRACKED_CLIENTS = 10000
    EXEMPT_PATHS = {"/health", "/healthz", "/ready"}

    def __init__(self, app, requests_per_minute: int = 120):
        super().__init__(app)
        self.rpm = requests_per_minute
        self.clients: Dict[str, Tuple[int, float]] = {}

    def _evict_stale(self, now: float) -> None:
        if len(self.clients) < self.MAX_TRACKED_CLIENTS:
            return
        stale_keys = [k for k, (_, ts) in self.clients.items() if now - ts > 60]
        for k in stale_keys:
            self.clients.pop(k, None)
        if len(self.clients) >= self.MAX_TRACKED_CLIENTS:
            self.clients.clear()

    async def dispatch(self, request: Request, call_next):
        if request.url.path in self.EXEMPT_PATHS:
            return await call_next(request)

        client_ip = request.client.host if request.client else "127.0.0.1"
        now = time.time()
        self._evict_stale(now)

        count, first_time = self.clients.get(client_ip, (0, now))
        if now - first_time > 60:
            count = 1
            first_time = now
        else:
            count += 1

        self.clients[client_ip] = (count, first_time)

        if count > self.rpm:
            logger.warning("API rate limit exceeded for client", client_ip=client_ip, count=count)
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "error_code": "RATE_LIMIT_EXCEEDED",
                    "detail": "Rate limit exceeded. Please wait 60 seconds before retrying.",
                },
                headers={"Retry-After": "60"},
            )

        return await call_next(request)

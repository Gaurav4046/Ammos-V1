"""
AMMOS V1 — Optional Supabase REST / Auth / Storage Adapter (Phase 8)
"""

from typing import Any, Dict, Optional
import httpx
from backend.config import settings


class SupabaseIntegrationClient:
    """Optional Supabase integration using SUPABASE_URL and SUPABASE_KEY."""

    def is_configured(self) -> bool:
        return bool(
            settings.SUPABASE_URL
            and settings.SUPABASE_KEY
            and settings.SUPABASE_URL.startswith("https://")
        )

    async def health_check(self) -> Dict[str, Any]:
        if not self.is_configured():
            return {"configured": False, "status": "OPTIONAL_NOT_CONFIGURED"}
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(
                    f"{settings.SUPABASE_URL.rstrip('/')}/rest/v1/",
                    headers={"apikey": settings.SUPABASE_KEY or ""},
                )
                return {"configured": True, "status": "REACHABLE" if resp.status_code < 500 else "ERROR", "http_status": resp.status_code}
        except Exception as exc:
            return {"configured": True, "status": "UNREACHABLE", "error": str(exc)}


supabase_client = SupabaseIntegrationClient()
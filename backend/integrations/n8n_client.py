"""
AMMOS V1 — n8n External Workflow Integration Client (Optional Configured Provider)
Dispatches authenticated webhook triggers to n8n when N8N_WEBHOOK_URL is configured.
"""

from typing import Any, Dict, Optional
import httpx
from backend.config import settings
from backend.logging import logger


class N8NWorkflowClient:
    """Client for triggering selected external n8n workflows."""

    def is_configured(self) -> bool:
        url = settings.N8N_WEBHOOK_URL
        return bool(url and url.startswith("http") and "replace-with" not in url)

    async def trigger_workflow(self, workflow_name: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        if not self.is_configured():
            logger.info("n8n workflow dispatch skipped (N8N_WEBHOOK_URL not configured)", workflow=workflow_name)
            return {"status": "SKIPPED_NOT_CONFIGURED", "workflow": workflow_name}

        headers = {"Content-Type": "application/json"}
        if settings.N8N_API_KEY:
            headers["X-N8N-API-KEY"] = settings.N8N_API_KEY

        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(
                f"{settings.N8N_WEBHOOK_URL.rstrip('/')}/{workflow_name}",
                json=payload,
                headers=headers,
            )
            resp.raise_for_status()
            return {"status": "DISPATCHED", "workflow": workflow_name, "http_status": resp.status_code}


n8n_client = N8NWorkflowClient()
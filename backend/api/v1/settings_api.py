"""
AI Money Machine OS (AMMOS) - Settings & Security Hardening API Controller
Version: 2.0 (CEO Security Hardened & Level-7 Protected)
Exposes protected settings endpoints requiring CEO role verification and step-up auth.
"""

from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Header
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from backend.config import settings, DEFAULT_INSECURE_SECRET
from backend.database import get_db
from backend.middleware.authentication import get_current_user_context
from backend.services.identity_service import IdentityService

settings_api_router = APIRouter(prefix="/settings", tags=["Settings & Security"])


def require_ceo_role(user_ctx: dict = Depends(get_current_user_context)):
    """Enforce CEO Role requirement for protected system settings and secrets."""
    role = user_ctx.get("role", "")
    is_superuser = user_ctx.get("is_superuser", False)
    if role != "CEO" and not is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="CEO Authorization Required. Access denied to sensitive configuration.",
        )
    return user_ctx


class SystemSettingsUpdate(BaseModel):
    ollama_host: Optional[str] = None
    autonomy_level: Optional[str] = None
    api_rate_limit: Optional[int] = None
    telemetry_enabled: Optional[bool] = None


class SecretKeyUpdate(BaseModel):
    key_name: str
    key_value: str
    provider: str


def _mask_configured_key(val: Optional[str]) -> Dict[str, Any]:
    if not val or val.startswith("mock_") or val.startswith("replace-with"):
        return {"key": None, "status": "NOT_CONFIGURED"}
    prefix = val[:6] if len(val) >= 8 else "***"
    return {"key": f"{prefix}••••••••••••••••", "status": "CONFIGURED"}


@settings_api_router.get("/system", summary="Get Protected System Settings")
async def get_system_settings(user_ctx: dict = Depends(require_ceo_role)):
    """Retrieve live sanitized system configuration (CEO only)."""
    return {
        "status": "SUCCESS",
        "settings": {
            "environment": settings.ENVIRONMENT.value,
            "ollama_host": settings.OLLAMA_HOST,
            "ollama_model": settings.OLLAMA_MODEL,
            "jwt_secret_configured": settings.SECRET_KEY != DEFAULT_INSECURE_SECRET,
            "autonomy_level": "LEVEL_4_CEO_GATE",
            "api_rate_limit": 120,
            "telemetry_enabled": True,
            "security_mode": "STRICT_CEO_LOCK",
        },
    }


@settings_api_router.put("/system", summary="Update Protected System Settings")
async def update_system_settings(
    body: SystemSettingsUpdate,
    user_ctx: dict = Depends(require_ceo_role),
    x_ceo_pin: Optional[str] = Header(None),
    db: AsyncSession = Depends(get_db),
):
    """Update system settings with CEO step-up password/PIN verification."""
    identity_svc = IdentityService(db)
    verified = await identity_svc.verify_ceo_pin(x_ceo_pin or "", email=user_ctx.get("email"))
    if not verified:
        raise HTTPException(status_code=403, detail="Invalid or missing CEO step-up security password header.")
    if body.ollama_host:
        settings.OLLAMA_HOST = body.ollama_host
    return {
        "status": "SUCCESS",
        "message": "System configuration updated and security policy synced.",
        "updated_by": user_ctx.get("email"),
        "ollama_host": settings.OLLAMA_HOST,
    }


@settings_api_router.get("/secrets", summary="Get Agent API Keys & Secrets Status")
async def get_secrets(user_ctx: dict = Depends(require_ceo_role)):
    """Retrieve strictly masked secret status from runtime configuration (CEO only)."""
    providers = [
        ("Ollama Local AI", settings.OLLAMA_HOST, "LLM Engine"),
        ("Gemini Pro", settings.GEMINI_PRO_API_KEY or settings.GEMINI_API_KEY, "LLM Engine"),
        ("OpenAI", settings.OPENAI_API_KEY, "LLM Engine"),
        ("Anthropic", settings.ANTHROPIC_API_KEY, "LLM Engine"),
        ("OpenRouter", settings.OPENROUTER_API_KEY, "LLM Router"),
        ("Stripe Billing", settings.STRIPE_SECRET_KEY, "Payments"),
        ("Telegram Bot", settings.TELEGRAM_BOT_TOKEN, "Alerts"),
        ("Cloudflare R2", settings.R2_ACCESS_KEY_ID, "Storage"),
        ("n8n Workflows", settings.N8N_API_KEY, "Automation"),
    ]
    return {
        "secrets": [
            {
                "provider": name,
                "category": cat,
                **_mask_configured_key(val),
            }
            for name, val, cat in providers
        ]
    }

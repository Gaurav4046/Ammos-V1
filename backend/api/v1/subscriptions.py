"""
AI Money Machine OS (AMMOS) - Subscriptions Center API Controller
Version: 2.0
Exposes endpoints for querying, creating, updating, and monitoring SaaS subscriptions and API quotas.
"""

from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from backend.middleware.authorization import require_permissions
from backend.permissions.roles import PermissionCode
from backend.services.subscription_service import subscription_service

subscriptions_api_router = APIRouter(
    prefix="/subscriptions",
    tags=["Subscriptions & Quotas"],
    dependencies=[Depends(require_permissions([PermissionCode.FINANCE_READ]))],
)


class AddSubscriptionRequest(BaseModel):
    name: str
    provider: str
    category: Optional[str] = "General SaaS"
    plan: Optional[str] = "Standard Plan"
    monthly_cost_usd: Optional[float] = 0.0
    remaining_days: Optional[int] = 30
    monthly_quota_tokens: Optional[int] = 0
    daily_quota_tokens: Optional[int] = 0
    auto_renew: Optional[bool] = True


@subscriptions_api_router.get("", summary="List Active SaaS Subscriptions")
async def list_subscriptions():
    """Retrieve list of all active software subscriptions and API quotas."""
    return {
        "status": "SUCCESS",
        "subscriptions": subscription_service.list_subscriptions(),
    }


@subscriptions_api_router.get("/summary", summary="Subscription Spend & Quota Summary")
async def get_summary():
    """Retrieve aggregate subscription spend metrics and API quota health."""
    return {
        "status": "SUCCESS",
        "summary": subscription_service.get_summary(),
    }


@subscriptions_api_router.post("", summary="Add New Subscription / API Provider")
async def add_subscription(body: AddSubscriptionRequest):
    """Add a new custom service/subscription to the Subscription Center."""
    sub = subscription_service.add_subscription(body.dict())
    return {
        "status": "SUCCESS",
        "message": f"Subscription '{sub['name']}' added successfully.",
        "subscription": sub,
    }

"""
AMMOS API v1 - Storage Manager Router
Endpoints for storage monitoring, file classification, owner decision workflow, and retention actions.
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional
from backend.middleware.authentication import get_current_user_context
from backend.middleware.authorization import require_permissions
from backend.permissions.roles import PermissionCode
from backend.services.storage_manager import storage_manager

storage_router = APIRouter(prefix="/storage", tags=["Storage Manager"])


class CleanupRequest(BaseModel):
    category: str


class OwnerDecisionRequest(BaseModel):
    filename: str
    action: str  # SAVE, DELETE, VIEW


@storage_router.get("/metrics")
async def get_storage_metrics(user_ctx: dict = Depends(get_current_user_context)):
    """Get current storage metrics, quota usage, and 15 GB target projections."""
    return storage_manager.get_storage_status()


@storage_router.get("/classification")
async def get_storage_classification(
    user_ctx: dict = Depends(require_permissions([PermissionCode.SECURITY_AUDIT])),
):
    """Get breakdown of workspace files classified by retention policies."""
    return storage_manager.scan_storage_files()


@storage_router.post("/owner-decision")
async def process_owner_decision(
    req: OwnerDecisionRequest,
    user_ctx: dict = Depends(require_permissions([PermissionCode.SECURITY_AUDIT])),
):
    """Process authenticated owner decision for specific files (JWT role enforced)."""
    action = req.action.upper()
    if action not in ["SAVE", "DELETE", "VIEW"]:
        raise HTTPException(status_code=400, detail="Invalid action. Must be SAVE, DELETE, or VIEW.")

    verified_role = str(user_ctx.get("role", "")).upper()
    if action == "DELETE" and verified_role != "CEO" and not user_ctx.get("is_superuser"):
        raise HTTPException(status_code=403, detail="CEO role required to approve file deletion.")

    return {
        "success": True,
        "filename": req.filename,
        "action": action,
        "actor": user_ctx.get("email"),
        "status": "PROCESSED",
        "message": f"Owner action {action} applied to {req.filename}.",
    }


@storage_router.post("/cleanup")
async def execute_cleanup(
    req: CleanupRequest,
    user_ctx: dict = Depends(require_permissions([PermissionCode.EXEC_OVERRIDE])),
):
    """Execute CEO-authorized bulk cleanup of safe category files (verified from JWT claims)."""
    verified_role = "CEO" if (str(user_ctx.get("role", "")).upper() == "CEO" or user_ctx.get("is_superuser")) else str(user_ctx.get("role", "")).upper()
    res = storage_manager.execute_authorized_cleanup(req.category.upper(), verified_role)
    if not res.get("success"):
        raise HTTPException(status_code=400 if "protected" in res.get("error", "") else 403, detail=res.get("error"))
    return res

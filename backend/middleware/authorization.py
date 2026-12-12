"""
AI Money Machine OS (AMMOS) - Level 7 RBAC Authorization Guard
Version: 1.0
Enforces fine-grained permission codes against user role capabilities.
"""

from typing import Callable, List
from fastapi import Depends
from backend.middleware.authentication import get_current_user_context
from backend.permissions.roles import ROLE_PERMISSIONS_MAP, PermissionCode, normalize_role_name
from backend.exceptions import AuthorizationError


def require_permissions(required_permissions: List[PermissionCode]) -> Callable:
    """Dependency factory checking if authenticated user possesses required Level 7 permissions."""
    async def permission_guard(user_ctx: dict = Depends(get_current_user_context)):
        user_role = normalize_role_name(str(user_ctx.get("role", "VIEWER")))
        if user_ctx.get("is_superuser") is True and user_role == "CEO":
            return user_ctx
        user_permissions = ROLE_PERMISSIONS_MAP.get(user_role, [])

        for perm in required_permissions:
            if perm not in user_permissions:
                raise AuthorizationError(
                    message=f"Insufficient permissions. Required permission '{perm.value}' is missing.",
                    details={"user_role": user_role, "required_permission": perm.value},
                )
        return user_ctx

    return permission_guard

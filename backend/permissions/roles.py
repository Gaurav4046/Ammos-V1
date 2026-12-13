"""
AI Money Machine OS (AMMOS) - Level 7 RBAC Fine-Grained Permissions
Version: 1.0
Centralized authority definition for Level 7 Security Architecture.
"""

from enum import Enum


class PermissionCode(str, Enum):
    # Executive & Global System Permissions
    EXEC_READ = "exec:read"
    EXEC_WRITE = "exec:write"
    EXEC_OVERRIDE = "exec:override"

    # Research Department
    RESEARCH_SUBMIT = "research:submit"
    RESEARCH_READ = "research:read"
    RESEARCH_DELETE = "research:delete"

    # Product Factory
    PRODUCT_CREATE = "product:create"
    PRODUCT_READ = "product:read"
    PRODUCT_UPDATE = "product:update"
    PRODUCT_DELETE = "product:delete"
    PRODUCT_PUBLISH = "product:publish"

    # Workflow Department
    WORKFLOW_TRIGGER = "workflow:trigger"
    WORKFLOW_READ = "workflow:read"
    WORKFLOW_CANCEL = "workflow:cancel"

    # Approval Center
    APPROVAL_READ = "approval:read"
    APPROVAL_DECIDE = "approval:decide"

    # Finance Department
    FINANCE_READ = "finance:read"
    FINANCE_RECONCILE = "finance:reconcile"

    # Security & Admin
    SECURITY_AUDIT = "security:audit"
    ADMIN_MANAGE_USERS = "admin:manage_users"


# Role-Permission Mapping Matrix
ROLE_PERMISSIONS_MAP = {
    "CEO": list(PermissionCode),  # CEO possesses all Level 7 permissions
    "ADMINISTRATOR": [
        PermissionCode.EXEC_READ,
        PermissionCode.RESEARCH_SUBMIT,
        PermissionCode.RESEARCH_READ,
        PermissionCode.PRODUCT_CREATE,
        PermissionCode.PRODUCT_READ,
        PermissionCode.PRODUCT_UPDATE,
        PermissionCode.WORKFLOW_TRIGGER,
        PermissionCode.WORKFLOW_READ,
        PermissionCode.WORKFLOW_CANCEL,
        PermissionCode.APPROVAL_READ,
        PermissionCode.APPROVAL_DECIDE,
        PermissionCode.FINANCE_READ,
        PermissionCode.SECURITY_AUDIT,
        PermissionCode.ADMIN_MANAGE_USERS,
    ],
    "ADMIN": [
        PermissionCode.EXEC_READ,
        PermissionCode.RESEARCH_SUBMIT,
        PermissionCode.RESEARCH_READ,
        PermissionCode.PRODUCT_CREATE,
        PermissionCode.PRODUCT_READ,
        PermissionCode.PRODUCT_UPDATE,
        PermissionCode.WORKFLOW_TRIGGER,
        PermissionCode.WORKFLOW_READ,
        PermissionCode.WORKFLOW_CANCEL,
        PermissionCode.APPROVAL_READ,
        PermissionCode.APPROVAL_DECIDE,
        PermissionCode.FINANCE_READ,
        PermissionCode.SECURITY_AUDIT,
        PermissionCode.ADMIN_MANAGE_USERS,
    ],
    "DEPARTMENT_DIRECTOR": [
        PermissionCode.RESEARCH_SUBMIT,
        PermissionCode.RESEARCH_READ,
        PermissionCode.PRODUCT_CREATE,
        PermissionCode.PRODUCT_READ,
        PermissionCode.PRODUCT_UPDATE,
        PermissionCode.WORKFLOW_TRIGGER,
        PermissionCode.WORKFLOW_READ,
        PermissionCode.APPROVAL_READ,
        PermissionCode.APPROVAL_DECIDE,
        PermissionCode.FINANCE_READ,
    ],
    "MANAGER": [
        PermissionCode.RESEARCH_SUBMIT,
        PermissionCode.RESEARCH_READ,
        PermissionCode.PRODUCT_CREATE,
        PermissionCode.PRODUCT_READ,
        PermissionCode.PRODUCT_UPDATE,
        PermissionCode.WORKFLOW_TRIGGER,
        PermissionCode.WORKFLOW_READ,
        PermissionCode.APPROVAL_READ,
        PermissionCode.APPROVAL_DECIDE,
        PermissionCode.FINANCE_READ,
    ],
    "AI_AGENT": [
        PermissionCode.RESEARCH_SUBMIT,
        PermissionCode.RESEARCH_READ,
        PermissionCode.PRODUCT_CREATE,
        PermissionCode.PRODUCT_READ,
        PermissionCode.PRODUCT_UPDATE,
        PermissionCode.WORKFLOW_TRIGGER,
        PermissionCode.WORKFLOW_READ,
    ],
    "EMPLOYEE": [
        PermissionCode.RESEARCH_SUBMIT,
        PermissionCode.RESEARCH_READ,
        PermissionCode.PRODUCT_CREATE,
        PermissionCode.PRODUCT_READ,
        PermissionCode.PRODUCT_UPDATE,
        PermissionCode.WORKFLOW_TRIGGER,
        PermissionCode.WORKFLOW_READ,
    ],
    "VIEWER": [
        PermissionCode.RESEARCH_READ,
        PermissionCode.PRODUCT_READ,
        PermissionCode.WORKFLOW_READ,
    ],
    "DEMO_ACCESS": [
        PermissionCode.EXEC_READ,
        PermissionCode.RESEARCH_READ,
        PermissionCode.RESEARCH_SUBMIT,
        PermissionCode.PRODUCT_READ,
        PermissionCode.PRODUCT_CREATE,
        PermissionCode.PRODUCT_UPDATE,
        PermissionCode.WORKFLOW_READ,
        PermissionCode.WORKFLOW_TRIGGER,
        PermissionCode.APPROVAL_READ,
        PermissionCode.FINANCE_READ,
    ],
}


def normalize_role_name(role: str) -> str:
    """Normalize user role string consistently across RBAC guards."""
    clean = (role or "VIEWER").strip().upper()
    if clean in ROLE_PERMISSIONS_MAP:
        return clean
    return "VIEWER"

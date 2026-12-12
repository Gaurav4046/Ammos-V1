"""
AI Money Machine OS (AMMOS) - Level 7 RBAC Security Test Suite
Version: 1.0
Tests role permission enforcement, permission codes, and unauthorized request rejection.
"""

import pytest
from backend.permissions.roles import ROLE_PERMISSIONS_MAP, PermissionCode


def test_ceo_role_has_all_permissions():
    """Verify CEO role possesses complete Level 7 permission access."""
    ceo_permissions = ROLE_PERMISSIONS_MAP.get("CEO", [])
    assert len(ceo_permissions) == len(list(PermissionCode))


def test_viewer_role_is_strictly_read_only():
    """Verify VIEWER role has only read-level permissions."""
    viewer_permissions = ROLE_PERMISSIONS_MAP.get("VIEWER", [])
    for perm in viewer_permissions:
        assert ":read" in perm.value

"""
AI Money Machine OS (AMMOS) - Standardized Exception Hierarchy
Version: 1.0
"""

from typing import Any, Dict, Optional
from fastapi import status
from backend.constants import ErrorCategory


class AMMOSBaseException(Exception):
    """Base exception class for all AI Money Machine OS domain errors."""

    def __init__(
        self,
        message: str,
        error_id: str,
        category: ErrorCategory,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        retry_guidance: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message)
        self.message = message
        self.error_id = error_id
        self.category = category
        self.status_code = status_code
        self.retry_guidance = retry_guidance
        self.details = details or {}


class AuthenticationError(AMMOSBaseException):
    """Raised when authentication fails (e.g. invalid session, bad token)."""

    def __init__(self, message: str = "Authentication failed.", details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_id="ERR_AUTH_001",
            category=ErrorCategory.SECURITY_FAILURE,
            status_code=status.HTTP_401_UNAUTHORIZED,
            retry_guidance="REAUTHENTICATE",
            details=details,
        )


class AuthorizationError(AMMOSBaseException):
    """Raised when user/agent has insufficient Level 7 RBAC permissions."""

    def __init__(self, message: str = "Permission denied.", details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_id="ERR_AUTH_002",
            category=ErrorCategory.SECURITY_FAILURE,
            status_code=status.HTTP_403_FORBIDDEN,
            retry_guidance="REQUEST_PERMISSIONS",
            details=details,
        )


class BusinessRuleValidationError(AMMOSBaseException):
    """Raised when business logic validation fails (e.g. QA Score < 75)."""

    def __init__(self, message: str, error_id: str = "ERR_BIZ_001", details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_id=error_id,
            category=ErrorCategory.BUSINESS_RULE_FAILURE,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            retry_guidance="CORRECT_INPUT_AND_RETRY",
            details=details,
        )


class ResourceNotFoundError(AMMOSBaseException):
    """Raised when requested entity is not found in persistent store."""

    def __init__(self, resource_type: str, resource_id: Any):
        super().__init__(
            message=f"{resource_type} with ID '{resource_id}' was not found.",
            error_id="ERR_NOT_FOUND_001",
            category=ErrorCategory.BUSINESS_VALIDATION_FAILURE,
            status_code=status.HTTP_404_NOT_FOUND,
            retry_guidance="VERIFY_IDENTIFIER",
            details={"resource_type": resource_type, "resource_id": str(resource_id)},
        )


class WorkflowExecutionError(AMMOSBaseException):
    """Raised when a workflow node or agent step execution fails."""

    def __init__(self, message: str, workflow_id: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_id="ERR_WF_001",
            category=ErrorCategory.SYSTEM_FAILURE,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            retry_guidance="AUTOMATIC_RETRY_VIA_Q6",
            details={"workflow_id": workflow_id, **(details or {})},
        )


class RateLimitExceededError(AMMOSBaseException):
    """Raised when API rate limits or AI token caps are exceeded."""

    def __init__(self, message: str = "Rate limit exceeded.", retry_after_seconds: int = 60):
        super().__init__(
            message=message,
            error_id="ERR_RATE_001",
            category=ErrorCategory.TRANSIENT_FAILURE,
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            retry_guidance=f"RETRY_AFTER_{retry_after_seconds}_SECONDS",
            details={"retry_after_seconds": retry_after_seconds},
        )

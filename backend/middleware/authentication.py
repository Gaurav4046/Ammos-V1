"""
AI Money Machine OS (AMMOS) - Authentication & JWT Session Middleware
Version: 1.0
Verifies JWT Bearer Tokens and injects authenticated User / Agent context into Request.
"""

from typing import Optional, Dict, Any
from fastapi import Request, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from backend.config import settings
from backend.exceptions import AuthenticationError

security_bearer = HTTPBearer(auto_error=False)


def decode_access_token(token: str) -> Dict[str, Any]:
    """Decode and validate JWT access token using settings.SECRET_KEY."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except JWTError as exc:
        raise AuthenticationError(message="Invalid or expired access token.", details={"error": str(exc)})


async def get_current_user_context(request: Request) -> Dict[str, Any]:
    """
    Extract authenticated user/agent context from Authorization header.
    When REQUIRE_LOGIN_FOR_DASHBOARD is False and no Bearer header is sent,
    returns the direct CEO workspace context so the dashboard opens without login.
    Invalid Bearer tokens are always rejected with 401.
    """
    auth_header = request.headers.get("Authorization")
    if auth_header:
        if not auth_header.startswith("Bearer "):
            raise AuthenticationError(message="Authentication required. Missing or invalid Authorization header.")
        token = auth_header.split(" ", 1)[1].strip()
        if not token:
            raise AuthenticationError(message="Authentication required. Empty Bearer token.")
        return decode_access_token(token)

    if getattr(settings, "REQUIRE_LOGIN_FOR_DASHBOARD", False):
        raise AuthenticationError(message="Authentication required. Missing or invalid Authorization header.")

    return {
        "sub": "demo-viewer",
        "email": "demo@ammos.local",
        "role": "DEMO_ACCESS",
        "full_name": "AMMOS Demo Viewer",
        "is_superuser": False,
        "is_demo_session": True,
        "auth_mode": "SAFE_DEMO_ACCESS",
    }

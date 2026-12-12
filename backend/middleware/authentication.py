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
    """Extract authenticated user/agent context from Authorization header."""
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise AuthenticationError(message="Authentication required. Missing or invalid Authorization header.")

    token = auth_header.split(" ")[1]
    payload = decode_access_token(token)
    return payload

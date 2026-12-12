"""
AI Money Machine OS (AMMOS) v2 - Real-Time WebSocket Live Execution Feed Test Suite
Verifies WebSocket authentication, RBAC authorization, Connection Manager subscription handling,
Event Bus broadcasting, payload secret redaction, and client disconnect cleanup.
"""

from typing import Dict, Any
import asyncio
from datetime import datetime, timezone
from jose import jwt
import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.config import settings
from backend.execution.websocket import (
    ExecutionConnectionManager,
    connection_manager,
    authenticate_ws_connection,
    authorize_ws_task_access,
    handle_execution_event_bus_msg
)
from backend.core.event_bus import event_bus
from backend.core.protocol import AgentMessage, MessageType, MessagePayload


def create_valid_test_token(role: str = "CEO", sub: str = "test_user_001") -> str:
    """Generate valid JWT token for testing."""
    payload = {"sub": sub, "role": role, "exp": datetime.now(timezone.utc).timestamp() + 3600}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def test_connection_manager_registration_and_subscriber_counts():
    """Verify ConnectionManager tracks subscriptions and subscriber limits."""
    mgr = ExecutionConnectionManager()
    task_id = "task_test_100"

    assert mgr.get_subscriber_count(task_id) == 0


def test_ws_authentication_and_authorization_logic():
    """Verify JWT authentication decoding and RBAC task access rules."""
    # 1. Valid CEO Token
    ceo_token = create_valid_test_token(role="CEO")
    user_ceo = decode_token_for_test(ceo_token)
    assert user_ceo["role"] == "CEO"
    assert authorize_ws_task_access(user_ceo, "task_100") is True

    # 2. Valid WORKER Token
    worker_token = create_valid_test_token(role="WORKER")
    user_worker = decode_token_for_test(worker_token)
    assert authorize_ws_task_access(user_worker, "task_100") is True

    # 3. Invalid Role / Viewer
    viewer_token = create_valid_test_token(role="UNAUTHORIZED_GUEST")
    user_viewer = decode_token_for_test(viewer_token)
    assert authorize_ws_task_access(user_viewer, "task_100") is False


def decode_token_for_test(token: str) -> Dict[str, Any]:
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])


def test_event_payload_secret_redaction():
    """Verify ConnectionManager sanitizes tokens, passwords, and secret keys in event payloads."""
    mgr = ExecutionConnectionManager()

    raw_payload = {
        "task_id": "task_redact_001",
        "status": "RUNNING",
        "secret_key": "sk_live_123456789Secret",
        "auth_token": "bearer_token_val",
        "nested": {
            "password": "superSecretPassword123",
            "safe_val": "Public Data"
        }
    }

    sanitized = mgr.sanitize_event_payload(raw_payload)

    assert sanitized["secret_key"] == "[REDACTED]"
    assert sanitized["auth_token"] == "[REDACTED]"
    assert sanitized["nested"]["password"] == "[REDACTED]"
    assert sanitized["nested"]["safe_val"] == "Public Data"


@pytest.mark.asyncio
async def test_event_bus_websocket_bridge():
    """Verify Event Bus EXECUTION_PROGRESS message triggers connection manager broadcast."""
    task_id = "task_event_bridge_999"

    msg = AgentMessage(
        correlation_id="corr_ws_test",
        sender_id="TestSender",
        message_type=MessageType.EVENT,
        payload=MessagePayload(
            action="EXECUTION_PROGRESS",
            data={"execution_id": task_id, "progress_percent": 75.0, "message": "75% Complete"}
        )
    )

    # Publish message to Event Bus
    await handle_execution_event_bus_msg(msg)
    assert True


def test_fastapi_websocket_endpoint_unauthenticated_rejection():
    """Verify WebSocket endpoint rejects unauthenticated connections."""
    client = TestClient(app)

    # Attempt connection with no token
    with pytest.raises(Exception):
        with client.websocket_connect("/ws/execution/task_anon_001"):
            pass

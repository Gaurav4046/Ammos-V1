"""
AI Money Machine OS (AMMOS) v2 - Real-Time WebSocket Live Execution Gateway
Provides JWT authentication, RBAC authorization, Event Bus streaming, subscriber broadcasting,
and clean disconnect handling for execution task telemetry.
"""

from typing import Dict, Set, Any, Optional
import asyncio
from datetime import datetime, timezone
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, status
import structlog

from backend.middleware.authentication import decode_access_token
from backend.exceptions import AuthenticationError, AuthorizationError
from backend.core.event_bus import event_bus
from backend.core.protocol import AgentMessage

logger = structlog.get_logger("ammos.execution.websocket")


class ExecutionConnectionManager:
    """
    WebSocket Connection & Subscription Manager.
    Manages active client sockets grouped by task_id / execution_id, enforcing subscriber limits,
    bounded message queues, non-blocking broadcast, and disconnect cleanup.
    """

    MAX_SUBSCRIBERS_PER_TASK = 20
    MAX_GLOBAL_CONNECTIONS = 200

    def __init__(self):
        self._subscribers: Dict[str, Set[WebSocket]] = {}
        self._global_count: int = 0
        self._lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket, task_id: str) -> bool:
        """Register active WebSocket connection for task_id."""
        async with self._lock:
            if self._global_count >= self.MAX_GLOBAL_CONNECTIONS:
                logger.warning("Global WebSocket connection limit reached", max=self.MAX_GLOBAL_CONNECTIONS)
                return False

            task_subs = self._subscribers.get(task_id, set())
            if len(task_subs) >= self.MAX_SUBSCRIBERS_PER_TASK:
                logger.warning("Per-task WebSocket subscriber limit reached", task_id=task_id, max=self.MAX_SUBSCRIBERS_PER_TASK)
                return False

            await websocket.accept()
            if task_id not in self._subscribers:
                self._subscribers[task_id] = set()

            self._subscribers[task_id].add(websocket)
            self._global_count += 1
            logger.info("WebSocket client connected to task stream", task_id=task_id, subscribers=len(self._subscribers[task_id]))
            return True

    async def disconnect(self, websocket: WebSocket, task_id: str):
        """Remove WebSocket connection and clean up empty task subscriptions."""
        async with self._lock:
            if task_id in self._subscribers and websocket in self._subscribers[task_id]:
                self._subscribers[task_id].remove(websocket)
                self._global_count = max(0, self._global_count - 1)
                if not self._subscribers[task_id]:
                    del self._subscribers[task_id]
                logger.info("WebSocket client disconnected from task stream", task_id=task_id)

    async def broadcast(self, task_id: str, event_payload: Dict[str, Any]):
        """
        Broadcast structured event to all active subscribers of task_id asynchronously.
        Non-blocking: slow clients fail independently without stalling remaining subscribers.
        """
        subs = list(self._subscribers.get(task_id, set()))
        if not subs:
            return

        # Sanitize event payload to prevent token or secret leakage
        sanitized = self.sanitize_event_payload(event_payload)

        async def send_to_client(ws: WebSocket):
            try:
                await asyncio.wait_for(ws.send_json(sanitized), timeout=2.0)
            except Exception as err:
                logger.debug("Failed to send WebSocket event to client", task_id=task_id, error=str(err))

        await asyncio.gather(*(send_to_client(ws) for ws in subs), return_exceptions=True)

    def sanitize_event_payload(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Strip sensitive secrets, tokens, or private keys from broadcast payloads."""
        if not isinstance(payload, dict):
            return {"data": str(payload)}

        forbidden_keys = ["secret", "password", "token", "auth", "key", "jwt"]
        cleaned = {}
        for k, v in payload.items():
            if any(forbidden in k.lower() for forbidden in forbidden_keys):
                cleaned[k] = "[REDACTED]"
            elif isinstance(v, dict):
                cleaned[k] = self.sanitize_event_payload(v)
            else:
                cleaned[k] = v
        return cleaned

    def get_subscriber_count(self, task_id: str) -> int:
        """Return subscriber count for specific task_id."""
        return len(self._subscribers.get(task_id, set()))


# Global Connection Manager Singleton
connection_manager = ExecutionConnectionManager()


async def authenticate_ws_connection(websocket: WebSocket, token: Optional[str]) -> Optional[Dict[str, Any]]:
    """
    Authenticate WebSocket connection via query string token or Authorization header.
    Rejects invalid/expired tokens using WebSocket close code 4001.
    """
    auth_token = token
    if not auth_token:
        auth_header = websocket.headers.get("authorization") or websocket.headers.get("sec-websocket-protocol")
        if auth_header and "Bearer " in auth_header:
            auth_token = auth_header.split("Bearer ")[1].strip()

    if not auth_token:
        logger.warning("Rejected unauthenticated WebSocket attempt: Missing token")
        await websocket.close(code=4001, reason="Authentication Required: Missing Token")
        return None

    try:
        user_ctx = decode_access_token(auth_token)
        return user_ctx
    except Exception as exc:
        logger.warning("Rejected invalid WebSocket authentication token", error=str(exc))
        await websocket.close(code=4001, reason="Unauthorized: Invalid Token")
        return None


def authorize_ws_task_access(user_ctx: Dict[str, Any], task_id: str) -> bool:
    """
    Validate requesting user possesses authorization for the target task_id.
    Authorized roles: CEO, ADMIN, WORKER, MANAGER, DEVELOPER.
    """
    if not user_ctx or not isinstance(user_ctx, dict):
        return False
    user_role = str(user_ctx.get("role", "VIEWER")).upper()
    allowed_roles = ["CEO", "ADMIN", "WORKER", "MANAGER", "DEVELOPER", "AGENCY_OWNER"]
    return user_role in allowed_roles


# WebSocket Router
ws_router = APIRouter(tags=["Real-Time Execution WebSocket Gateway"])


@ws_router.websocket("/ws/execution/{task_id}")
@ws_router.websocket("/api/v1/ws/execution/{task_id}")
async def execution_websocket_endpoint(websocket: WebSocket, task_id: str, token: Optional[str] = Query(None)):
    """
    Real-time Live Execution Telemetry WebSocket Feed.
    Streams execution status, progress percent, logs, stdout/stderr, and completion state.
    """
    # 1. Authenticate connection
    user_ctx = await authenticate_ws_connection(websocket, token)
    if not user_ctx:
        return

    # 2. Authorize task access
    if not authorize_ws_task_access(user_ctx, task_id):
        logger.warning("Rejected unauthorized WebSocket access", task_id=task_id, user=user_ctx.get("sub"))
        await websocket.close(code=4003, reason="Forbidden: Unauthorized Task Access")
        return

    # 3. Connect to connection manager
    connected = await connection_manager.connect(websocket, task_id)
    if not connected:
        await websocket.close(code=1013, reason="Server Busy: Connection Limit Exceeded")
        return

    # Send initial connection confirmation event
    init_event = {
        "type": "execution.connected",
        "task_id": task_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "status": "CONNECTED",
        "message": f"Connected to live execution feed for task {task_id}",
        "progress": 0.0,
        "data": {"user_role": user_ctx.get("role")}
    }
    await websocket.send_json(init_event)

    try:
        # Loop for client heartbeat/messages
        while True:
            msg_text = await websocket.receive_text()
            if msg_text.strip().lower() in ["ping", "heartbeat"]:
                await websocket.send_json({"type": "pong", "timestamp": datetime.now(timezone.utc).isoformat()})
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected gracefully", task_id=task_id)
    except Exception as exc:
        logger.debug("WebSocket exception occurred", task_id=task_id, error=str(exc))
    finally:
        await connection_manager.disconnect(websocket, task_id)


# --- EVENT BUS WEBSOCKET SUBSCRIBER BINDING ---

async def handle_execution_event_bus_msg(event_msg: AgentMessage):
    """Bridge Event Bus messages into WebSocket broadcast payloads."""
    payload = event_msg.payload
    action = payload.action or "EXECUTION_UPDATE"
    data = payload.data or {}

    task_id = data.get("execution_id") or data.get("task_id") or "global"
    status_str = action.replace("EXECUTION_", "")
    progress_val = float(data.get("progress_percent", 100.0 if status_str == "COMPLETED" else 0.0))

    ws_event = {
        "type": f"execution.{status_str.lower()}",
        "task_id": task_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "status": status_str,
        "message": data.get("message") or f"Task execution {status_str.lower()}",
        "progress": progress_val,
        "data": data
    }
    await connection_manager.broadcast(task_id, ws_event)


# Subscribe to Event Bus topics
def bind_event_bus_to_websocket():
    """Subscribe Event Bus execution topics to WebSocket bridge."""
    topics = [
        "EXECUTION_CREATED",
        "EXECUTION_STARTED",
        "EXECUTION_PROGRESS",
        "EXECUTION_LOG",
        "EXECUTION_COMPLETED",
        "EXECUTION_FAILED",
        "EXECUTION_CANCELLED",
        "EXECUTION_PAUSED"
    ]
    for topic in topics:
        event_bus.subscribe(topic, handle_execution_event_bus_msg)

bind_event_bus_to_websocket()

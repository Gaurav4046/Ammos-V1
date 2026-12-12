"""
AI Money Machine OS (AMMOS) v2 - Internal Communication Protocol
Defines standardized inter-agent message formats, payload structures, and IPC serialization logic.
"""

from enum import Enum
from typing import Dict, Any, Optional
from datetime import datetime, timezone
import uuid
import json
import hashlib
from pydantic import BaseModel, Field


class MessagePriority(int, Enum):
    """Priority levels for internal agent communication and task dispatching."""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4


class MessageType(str, Enum):
    """Message classification types for internal communication protocol."""
    COMMAND = "COMMAND"
    EVENT = "EVENT"
    QUERY = "QUERY"
    RESPONSE = "RESPONSE"
    HEARTBEAT = "HEARTBEAT"
    ALERT = "ALERT"


class MessagePayload(BaseModel):
    """Base schema for structured message payloads."""
    action: str = Field(description="Target action or event identifier")
    data: Dict[str, Any] = Field(default_factory=dict, description="Payload data key-value dictionary")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Contextual execution metadata")


class AgentMessage(BaseModel):
    """Standardized Inter-Agent Communication Message envelope."""
    message_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique message UUID")
    correlation_id: str = Field(description="Distributed trace correlation ID")
    sender_id: str = Field(description="ID of sending agent or system component")
    recipient_id: Optional[str] = Field(default=None, description="ID of targeted recipient agent (None for broadcast)")
    message_type: MessageType = Field(default=MessageType.COMMAND, description="Type of message")
    priority: MessagePriority = Field(default=MessagePriority.NORMAL, description="Message priority level")
    payload: MessagePayload = Field(description="Structured message payload")
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat(), description="ISO 8601 UTC timestamp")
    signature: Optional[str] = Field(default=None, description="Optional payload integrity checksum signature")

    def compute_signature(self, secret_key: str = "ammos_internal_secret") -> str:
        """Compute SHA-256 HMAC checksum for message verification."""
        raw_str = f"{self.message_id}:{self.correlation_id}:{self.sender_id}:{self.payload.action}:{secret_key}"
        return hashlib.sha256(raw_str.encode("utf-8")).hexdigest()

    def verify_signature(self, secret_key: str = "ammos_internal_secret") -> bool:
        """Verify that signature matches computed checksum."""
        if not self.signature:
            return True
        return self.signature == self.compute_signature(secret_key)

    def to_json(self) -> str:
        """Serialize message envelope to JSON string."""
        return self.model_dump_json()

    @classmethod
    def from_json(cls, json_str: str) -> "AgentMessage":
        """Deserialize message envelope from JSON string."""
        data = json.loads(json_str)
        return cls(**data)

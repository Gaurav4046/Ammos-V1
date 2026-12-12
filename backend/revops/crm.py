"""
AI Money Machine OS (AMMOS) v2 - Revenue Operations Layer CRM Engine
Manages 14-Stage Client Records, Searchable Client Timelines, Conversation Streams,
Risk/Priority ratings, and Account Notes.
"""

from typing import Dict, Any, List, Optional
import threading
from datetime import datetime, timezone
import structlog

from backend.revops.models import ClientRecord, ClientLifecycleStage, ClientTimelineItem

logger = structlog.get_logger("ammos.revops.crm")


class CRMManager:
    """Thread-safe Enterprise Client Relationship Management Engine."""

    def __init__(self):
        self._clients: Dict[str, ClientRecord] = {}
        self._timeline_items: List[ClientTimelineItem] = []
        self._lock = threading.RLock()
        self._seed_default_clients()

    def _seed_default_clients(self):
        """Initial production seed (starts empty for clean business operations)."""
        pass

    def create_client(
        self,
        name: str,
        company: str = "Independent Client",
        email: str = "",
        phone: str = "",
        status: ClientLifecycleStage = ClientLifecycleStage.LEAD,
        notes: str = ""
    ) -> ClientRecord:
        """Create and store a new ClientRecord."""
        with self._lock:
            client = ClientRecord(
                name=name,
                company=company,
                email=email,
                phone=phone,
                status=status,
                notes=notes,
                timeline=[{"event": "CLIENT_CREATED", "timestamp": datetime.now(timezone.utc).isoformat(), "details": "Client account created"}]
            )
            self._clients[client.client_id] = client
            
            # Log timeline item
            self._timeline_items.append(ClientTimelineItem(
                client_id=client.client_id,
                event_type="CLIENT_CREATED",
                description=f"Client created with status {status.value}",
                metadata={"company": company, "email": email}
            ))
            
            logger.info("Created CRM ClientRecord", client_id=client.client_id, name=name, status=status.value)
            return client

    def get_client(self, client_id: str) -> Optional[ClientRecord]:
        """Fetch client record by ID."""
        with self._lock:
            return self._clients.get(client_id)

    def list_clients(self, status: Optional[ClientLifecycleStage] = None) -> List[ClientRecord]:
        """Return list of all CRM client records, optionally filtered by stage."""
        with self._lock:
            clients = list(self._clients.values())
            if status:
                clients = [c for c in clients if c.status == status]
            return clients

    def update_status(self, client_id: str, new_status: ClientLifecycleStage, reason: str = "") -> bool:
        """Transition client through the 14-stage lifecycle."""
        with self._lock:
            client = self._clients.get(client_id)
            if not client:
                return False
            old_status = client.status
            client.status = new_status
            client.updated_at = datetime.now(timezone.utc).isoformat()
            
            # Record status transition event
            desc = f"Status transitioned from {old_status.value} to {new_status.value}."
            if reason:
                desc += f" Reason: {reason}"
            client.timeline.append({
                "event": "STATUS_CHANGED",
                "old_status": old_status.value,
                "new_status": new_status.value,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "details": desc
            })
            
            self._timeline_items.append(ClientTimelineItem(
                client_id=client_id,
                event_type="STATUS_CHANGED",
                description=desc,
                metadata={"old_status": old_status.value, "new_status": new_status.value, "reason": reason}
            ))
            
            logger.info("Updated CRM Client status", client_id=client_id, old_status=old_status.value, new_status=new_status.value)
            return True

    def add_timeline_event(self, client_id: str, event_type: str, details: str, metadata: Optional[Dict[str, Any]] = None) -> bool:
        """Add event entry to client timeline and searchable timeline audit log."""
        with self._lock:
            client = self._clients.get(client_id)
            if client:
                client.timeline.append({
                    "event": event_type,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "details": details
                })
                
                self._timeline_items.append(ClientTimelineItem(
                    client_id=client_id,
                    event_type=event_type,
                    description=details,
                    metadata=metadata or {}
                ))
                logger.debug("Added timeline event to client", client_id=client_id, event_name=event_type)
                return True
            return False

    def search_timeline(self, query: str, client_id: Optional[str] = None) -> List[ClientTimelineItem]:
        """Search across all client timelines for matching events/notes."""
        with self._lock:
            query_lower = query.lower()
            results = []
            for item in self._timeline_items:
                if client_id and item.client_id != client_id:
                    continue
                if (query_lower in item.event_type.lower() or 
                    query_lower in item.description.lower() or 
                    query_lower in str(item.metadata).lower()):
                    results.append(item)
            return results

    def add_conversation_message(self, client_id: str, sender: str, message: str) -> bool:
        """Add conversation entry to client interaction stream."""
        with self._lock:
            client = self._clients.get(client_id)
            if client:
                client.conversations.append({
                    "sender": sender,
                    "message": message,
                    "timestamp": datetime.now(timezone.utc).isoformat()
                })
                return True
            return False

    def update_revenue(self, client_id: str, delta_revenue: float) -> bool:
        """Update client lifetime revenue total."""
        with self._lock:
            client = self._clients.get(client_id)
            if client:
                client.revenue = round(client.revenue + delta_revenue, 2)
                return True
            return False

    def clear(self) -> None:
        """Clear CRM memory store."""
        with self._lock:
            self._clients.clear()
            self._timeline_items.clear()
            self._seed_default_clients()


# Global Singleton Instance
crm_manager = CRMManager()

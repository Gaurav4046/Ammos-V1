"""
AI Money Machine OS (AMMOS) v2 - Wave 4 Proposal Repository
Thread-safe repository providing CRUD, state machine transitions, searching, filtering, sorting, and pagination for Proposals.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import threading
import structlog

from backend.proposal.models import (
    ProposalItem,
    ProposalStatus,
    ProposalFilterSchema,
    PaginatedProposalResponse
)

logger = structlog.get_logger("ammos.proposal.repository")


class ProposalRepository:
    """Thread-safe Repository for managing ProposalItem records and state workflow transitions."""

    def __init__(self):
        self._items: Dict[str, ProposalItem] = {}
        self._lock = threading.RLock()

    def save(self, item: ProposalItem) -> ProposalItem:
        """Save a new or existing ProposalItem."""
        with self._lock:
            item.updated_at = datetime.now(timezone.utc).isoformat()
            self._items[item.id] = item
            logger.debug("Saved Proposal record", prop_id=item.id, title=item.title)
            return item

    def get_by_id(self, prop_id: str) -> Optional[ProposalItem]:
        """Retrieve a Proposal record by ID."""
        with self._lock:
            return self._items.get(prop_id)

    def update(self, prop_id: str, updates: Dict[str, Any]) -> Optional[ProposalItem]:
        """Update an existing Proposal record."""
        with self._lock:
            if prop_id not in self._items:
                return None
            item = self._items[prop_id]
            for key, val in updates.items():
                if hasattr(item, key) and val is not None:
                    setattr(item, key, val)
            item.updated_at = datetime.now(timezone.utc).isoformat()
            self._items[prop_id] = item
            logger.debug("Updated Proposal record", prop_id=prop_id)
            return item

    def update_status(self, prop_id: str, new_status: ProposalStatus) -> Optional[ProposalItem]:
        """Transition proposal status in state machine."""
        with self._lock:
            if prop_id not in self._items:
                return None
            item = self._items[prop_id]
            now_iso = datetime.now(timezone.utc).isoformat()
            item.status = new_status
            item.updated_at = now_iso

            if new_status == ProposalStatus.SUBMITTED:
                item.submitted_at = now_iso
            elif new_status == ProposalStatus.APPROVED:
                item.approved_at = now_iso
            elif new_status in (ProposalStatus.REJECTED, ProposalStatus.EXPIRED):
                item.rejected_at = now_iso

            self._items[prop_id] = item
            logger.info("Transitioned Proposal status", prop_id=prop_id, new_status=new_status.value)
            return item

    def delete(self, prop_id: str) -> bool:
        """Delete a Proposal record by ID."""
        with self._lock:
            if prop_id in self._items:
                del self._items[prop_id]
                logger.info("Deleted Proposal record", prop_id=prop_id)
                return True
            return False

    def list_all(self) -> List[ProposalItem]:
        """Return list of all Proposal records."""
        with self._lock:
            return list(self._items.values())

    def count(self) -> int:
        """Return total count of Proposal records."""
        with self._lock:
            return len(self._items)

    def clear(self) -> None:
        """Clear all Proposal records."""
        with self._lock:
            self._items.clear()

    def search_and_filter(
        self,
        filters: ProposalFilterSchema,
        page: int = 1,
        limit: int = 10,
        sort_by: str = "created_at",
        order: str = "desc"
    ) -> PaginatedProposalResponse:
        """Filter, search, sort, and paginate Proposal records."""
        with self._lock:
            items = list(self._items.values())

            # 1. Text Search Filter (q parameter)
            if filters.q:
                q_term = filters.q.lower().strip()
                items = [
                    i for i in items
                    if q_term in i.title.lower()
                    or q_term in i.document.executive_summary.lower()
                    or any(q_term in d.lower() for d in i.document.deliverables)
                ]

            # 2. Status Filter
            if filters.status:
                items = [i for i in items if i.status == filters.status]

            # 3. Client ID Filter
            if filters.client_id:
                items = [i for i in items if i.client_id == filters.client_id]

            # 4. Opportunity ID Filter
            if filters.opportunity_id:
                items = [i for i in items if i.opportunity_id == filters.opportunity_id]

            # 5. Price Range Filters
            if filters.min_price is not None:
                items = [i for i in items if i.document.pricing.get("final_price", 0) >= filters.min_price]
            if filters.max_price is not None:
                items = [i for i in items if i.document.pricing.get("final_price", 0) <= filters.max_price]

            # 6. Sorting
            reverse = (order.lower() == "desc")
            def sort_key(item: ProposalItem):
                val = getattr(item, sort_by, None)
                if val is None:
                    return 0
                return val

            items.sort(key=sort_key, reverse=reverse)

            # 7. Pagination
            total = len(items)
            page = max(1, page)
            limit = max(1, min(100, limit))
            total_pages = (total + limit - 1) // limit if total > 0 else 1

            start_idx = (page - 1) * limit
            end_idx = start_idx + limit
            page_items = items[start_idx:end_idx]

            return PaginatedProposalResponse(
                items=page_items,
                total=total,
                page=page,
                limit=limit,
                pages=total_pages
            )

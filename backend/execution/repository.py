"""
AI Money Machine OS (AMMOS) v2 - Wave 5 Execution Repository
Thread-safe repository providing CRUD, state workflow transitions, searching, filtering, sorting, pagination, and artifact queries.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import threading
import structlog

from backend.execution.models import (
    ExecutionRecord,
    ExecutionStatus,
    ArtifactItem,
    ExecutionFilterSchema,
    PaginatedExecutionResponse
)

logger = structlog.get_logger("ammos.execution.repository")


class ExecutionRepository:
    """Thread-safe Repository managing ExecutionRecord items, state machine transitions, and artifacts."""

    def __init__(self):
        self._items: Dict[str, ExecutionRecord] = {}
        self._lock = threading.RLock()

    def save(self, item: ExecutionRecord) -> ExecutionRecord:
        """Save a new or existing ExecutionRecord."""
        with self._lock:
            item.updated_at = datetime.now(timezone.utc).isoformat()
            self._items[item.id] = item
            logger.debug("Saved Execution record", exec_id=item.id, title=item.title)
            return item

    def get_by_id(self, exec_id: str) -> Optional[ExecutionRecord]:
        """Retrieve an Execution record by ID."""
        with self._lock:
            return self._items.get(exec_id)

    def update(self, exec_id: str, updates: Dict[str, Any]) -> Optional[ExecutionRecord]:
        """Update an existing Execution record."""
        with self._lock:
            if exec_id not in self._items:
                return None
            item = self._items[exec_id]
            for key, val in updates.items():
                if hasattr(item, key) and val is not None:
                    setattr(item, key, val)
            item.updated_at = datetime.now(timezone.utc).isoformat()
            self._items[exec_id] = item
            logger.debug("Updated Execution record", exec_id=exec_id)
            return item

    def update_status(self, exec_id: str, new_status: ExecutionStatus) -> Optional[ExecutionRecord]:
        """Transition execution status in state machine."""
        with self._lock:
            if exec_id not in self._items:
                return None
            item = self._items[exec_id]
            now_iso = datetime.now(timezone.utc).isoformat()
            item.status = new_status
            item.updated_at = now_iso

            if new_status == ExecutionStatus.RUNNING and not item.started_at:
                item.started_at = now_iso
            elif new_status in (ExecutionStatus.COMPLETED, ExecutionStatus.FAILED, ExecutionStatus.CANCELLED):
                item.completed_at = now_iso

            self._items[exec_id] = item
            logger.info("Transitioned Execution status", exec_id=exec_id, new_status=new_status.value)
            return item

    def get_artifacts(self, exec_id: str) -> List[ArtifactItem]:
        """Retrieve all output artifacts produced by an Execution record."""
        with self._lock:
            item = self._items.get(exec_id)
            if not item:
                return []
            return item.artifacts

    def delete(self, exec_id: str) -> bool:
        """Delete an Execution record by ID."""
        with self._lock:
            if exec_id in self._items:
                del self._items[exec_id]
                logger.info("Deleted Execution record", exec_id=exec_id)
                return True
            return False

    def list_all(self) -> List[ExecutionRecord]:
        """Return list of all Execution records."""
        with self._lock:
            return list(self._items.values())

    def count(self) -> int:
        """Return total count of Execution records."""
        with self._lock:
            return len(self._items)

    def clear(self) -> None:
        """Clear all Execution records."""
        with self._lock:
            self._items.clear()

    def search_and_filter(
        self,
        filters: ExecutionFilterSchema,
        page: int = 1,
        limit: int = 10,
        sort_by: str = "created_at",
        order: str = "desc"
    ) -> PaginatedExecutionResponse:
        """Filter, search, sort, and paginate Execution records."""
        with self._lock:
            items = list(self._items.values())

            # 1. Text Search Filter (q parameter)
            if filters.q:
                q_term = filters.q.lower().strip()
                items = [
                    i for i in items
                    if q_term in i.title.lower()
                    or any(q_term in t.name.lower() for t in i.plan.tasks)
                ]

            # 2. Status Filter
            if filters.status:
                items = [i for i in items if i.status == filters.status]

            # 3. Execution Type Filter
            if filters.execution_type:
                items = [i for i in items if i.execution_type == filters.execution_type]

            # 4. Proposal ID Filter
            if filters.proposal_id:
                items = [i for i in items if i.proposal_id == filters.proposal_id]

            # 5. Opportunity ID Filter
            if filters.opportunity_id:
                items = [i for i in items if i.opportunity_id == filters.opportunity_id]

            # 6. Sorting
            reverse = (order.lower() == "desc")
            def sort_key(item: ExecutionRecord):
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

            return PaginatedExecutionResponse(
                items=page_items,
                total=total,
                page=page,
                limit=limit,
                pages=total_pages
            )

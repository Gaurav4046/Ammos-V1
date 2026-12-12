"""
AI Money Machine OS (AMMOS) v2 - Wave 2 Opportunity Repository
Thread-safe repository providing CRUD operations, search, multi-field filtering, sorting, and pagination.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import threading
import structlog

from backend.opportunity.models import (
    OpportunityItem,
    OpportunityStatus,
    OpportunityFilterSchema,
    PaginatedOpportunityResponse
)

logger = structlog.get_logger("ammos.opportunity.repository")


class OpportunityRepository:
    """Thread-safe Repository for managing Opportunity records with CRUD, filtering, searching, and pagination."""

    def __init__(self):
        self._items: Dict[str, OpportunityItem] = {}
        self._lock = threading.RLock()

    def save(self, item: OpportunityItem) -> OpportunityItem:
        """Save a new or existing OpportunityItem."""
        with self._lock:
            item.updated_at = datetime.now(timezone.utc).isoformat()
            self._items[item.id] = item
            logger.debug("Saved Opportunity record", opp_id=item.id, title=item.title)
            return item

    def get_by_id(self, opp_id: str) -> Optional[OpportunityItem]:
        """Retrieve an Opportunity record by ID."""
        with self._lock:
            return self._items.get(opp_id)

    def update(self, opp_id: str, updates: Dict[str, Any]) -> Optional[OpportunityItem]:
        """Update an existing Opportunity record."""
        with self._lock:
            if opp_id not in self._items:
                return None
            item = self._items[opp_id]
            for key, val in updates.items():
                if hasattr(item, key) and val is not None:
                    setattr(item, key, val)
            item.updated_at = datetime.now(timezone.utc).isoformat()
            self._items[opp_id] = item
            logger.debug("Updated Opportunity record", opp_id=opp_id)
            return item

    def delete(self, opp_id: str) -> bool:
        """Delete an Opportunity record by ID."""
        with self._lock:
            if opp_id in self._items:
                del self._items[opp_id]
                logger.info("Deleted Opportunity record", opp_id=opp_id)
                return True
            return False

    def list_all(self) -> List[OpportunityItem]:
        """Return list of all Opportunity records."""
        with self._lock:
            return list(self._items.values())

    def count(self) -> int:
        """Return total count of Opportunity records."""
        with self._lock:
            return len(self._items)

    def clear(self) -> None:
        """Clear all Opportunity records."""
        with self._lock:
            self._items.clear()

    def search_and_filter(
        self,
        filters: OpportunityFilterSchema,
        page: int = 1,
        limit: int = 10,
        sort_by: str = "priority_score",
        order: str = "desc"
    ) -> PaginatedOpportunityResponse:
        """Filter, search, sort, and paginate Opportunity records."""
        with self._lock:
            items = list(self._items.values())

            # 1. Text Search Filter (q parameter)
            if filters.q:
                q_term = filters.q.lower().strip()
                items = [
                    i for i in items
                    if q_term in i.title.lower()
                    or q_term in i.description.lower()
                    or any(q_term in s.lower() for s in i.required_skills)
                    or q_term in i.category.lower()
                ]

            # 2. Category Filter
            if filters.category:
                items = [i for i in items if i.category.upper() == filters.category.upper()]

            # 3. Provider Filter
            if filters.provider:
                items = [i for i in items if i.provider.lower() == filters.provider.lower()]

            # 4. Status Filter
            if filters.status:
                items = [i for i in items if i.status == filters.status]

            # 5. Budget Range Filters
            if filters.min_budget is not None:
                items = [i for i in items if i.estimated_budget >= filters.min_budget]
            if filters.max_budget is not None:
                items = [i for i in items if i.estimated_budget <= filters.max_budget]

            # 6. Priority & Risk Threshold Filters
            if filters.min_priority is not None:
                items = [i for i in items if i.priority_score >= filters.min_priority]
            if filters.max_risk is not None:
                items = [i for i in items if i.risk_score <= filters.max_risk]

            # 7. Required Skill Filter
            if filters.required_skill:
                skill_term = filters.required_skill.lower().strip()
                items = [i for i in items if any(skill_term in s.lower() for s in i.required_skills)]

            # 8. Sorting
            reverse = (order.lower() == "desc")
            def sort_key(item: OpportunityItem):
                val = getattr(item, sort_by, None)
                if val is None:
                    return 0
                return val

            items.sort(key=sort_key, reverse=reverse)

            # 9. Pagination
            total = len(items)
            page = max(1, page)
            limit = max(1, min(100, limit))
            total_pages = (total + limit - 1) // limit if total > 0 else 1

            start_idx = (page - 1) * limit
            end_idx = start_idx + limit
            page_items = items[start_idx:end_idx]

            return PaginatedOpportunityResponse(
                items=page_items,
                total=total,
                page=page,
                limit=limit,
                pages=total_pages
            )

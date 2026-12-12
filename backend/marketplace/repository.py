"""
AI Money Machine OS (AMMOS) v2 - Wave 6 Marketplace Repository
Thread-safe repository providing CRUD, search, multi-field filtering, sorting, and pagination for Normalized Opportunities.
"""

from typing import Dict, Any, List, Optional
import threading
import structlog

from backend.marketplace.models import (
    NormalizedOpportunity,
    MarketplaceFilterSchema,
    PaginatedMarketplaceResponse
)

logger = structlog.get_logger("ammos.marketplace.repository")


class MarketplaceRepository:
    """Thread-safe Repository for managing NormalizedOpportunity records."""

    def __init__(self):
        self._items: Dict[str, NormalizedOpportunity] = {}
        self._lock = threading.RLock()

    def save(self, item: NormalizedOpportunity) -> NormalizedOpportunity:
        """Save a new or existing NormalizedOpportunity."""
        with self._lock:
            self._items[item.id] = item
            logger.debug("Saved NormalizedOpportunity record", item_id=item.id, title=item.title)
            return item

    def get_by_id(self, item_id: str) -> Optional[NormalizedOpportunity]:
        """Retrieve a NormalizedOpportunity by ID."""
        with self._lock:
            return self._items.get(item_id)

    def delete(self, item_id: str) -> bool:
        """Delete a NormalizedOpportunity record by ID."""
        with self._lock:
            if item_id in self._items:
                del self._items[item_id]
                logger.info("Deleted NormalizedOpportunity record", item_id=item_id)
                return True
            return False

    def list_all(self) -> List[NormalizedOpportunity]:
        """Return list of all NormalizedOpportunity records."""
        with self._lock:
            return list(self._items.values())

    def count(self) -> int:
        """Return total count of records."""
        with self._lock:
            return len(self._items)

    def clear(self) -> None:
        """Clear all records."""
        with self._lock:
            self._items.clear()

    def search_and_filter(
        self,
        filters: MarketplaceFilterSchema,
        page: int = 1,
        limit: int = 10,
        sort_by: str = "discovery_time",
        order: str = "desc"
    ) -> PaginatedMarketplaceResponse:
        """Filter, search, sort, and paginate NormalizedOpportunity records."""
        with self._lock:
            items = list(self._items.values())

            # 1. Text Search Filter (q parameter)
            if filters.q:
                q_term = filters.q.lower().strip()
                items = [
                    i for i in items
                    if q_term in i.title.lower()
                    or q_term in i.description.lower()
                    or any(q_term in s.lower() for s in i.skills)
                ]

            # 2. Provider Filter
            if filters.provider:
                items = [i for i in items if i.provider.lower() == filters.provider.lower()]

            # 3. Source Filter
            if filters.source:
                items = [i for i in items if i.source.lower() == filters.source.lower()]

            # 4. Category Filter
            if filters.category:
                items = [i for i in items if i.category.lower() == filters.category.lower()]

            # 5. Budget Range Filters
            if filters.min_budget is not None:
                items = [i for i in items if i.budget >= filters.min_budget]
            if filters.max_budget is not None:
                items = [i for i in items if i.budget <= filters.max_budget]

            # 6. Priority & Risk Threshold Filters
            if filters.min_priority is not None:
                items = [i for i in items if i.priority_score >= filters.min_priority]
            if filters.max_risk is not None:
                items = [i for i in items if i.risk_score <= filters.max_risk]

            # 7. Sorting
            reverse = (order.lower() == "desc")
            def sort_key(item: NormalizedOpportunity):
                val = getattr(item, sort_by, None)
                if val is None:
                    return 0
                return val

            items.sort(key=sort_key, reverse=reverse)

            # 8. Pagination
            total = len(items)
            page = max(1, page)
            limit = max(1, min(100, limit))
            total_pages = (total + limit - 1) // limit if total > 0 else 1

            start_idx = (page - 1) * limit
            end_idx = start_idx + limit
            page_items = items[start_idx:end_idx]

            return PaginatedMarketplaceResponse(
                items=page_items,
                total=total,
                page=page,
                limit=limit,
                pages=total_pages
            )

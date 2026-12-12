"""
AI Money Machine OS (AMMOS) v2 - Wave 3 Requirement Repository
Thread-safe repository providing CRUD, search, multi-field filtering, sorting, and pagination for Requirement Analyses.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import threading
import structlog

from backend.requirement.models import (
    RequirementAnalysis,
    RequirementFilterSchema,
    PaginatedRequirementResponse
)

logger = structlog.get_logger("ammos.requirement.repository")


class RequirementRepository:
    """Thread-safe Repository for managing RequirementAnalysis records with CRUD, filtering, search, and pagination."""

    def __init__(self):
        self._items: Dict[str, RequirementAnalysis] = {}
        self._lock = threading.RLock()

    def save(self, item: RequirementAnalysis) -> RequirementAnalysis:
        """Save a new or existing RequirementAnalysis."""
        with self._lock:
            item.updated_at = datetime.now(timezone.utc).isoformat()
            self._items[item.id] = item
            logger.debug("Saved RequirementAnalysis record", req_id=item.id)
            return item

    def get_by_id(self, req_id: str) -> Optional[RequirementAnalysis]:
        """Retrieve a RequirementAnalysis record by ID."""
        with self._lock:
            return self._items.get(req_id)

    def get_by_opportunity_id(self, opportunity_id: str) -> Optional[RequirementAnalysis]:
        """Retrieve a RequirementAnalysis record associated with an Opportunity ID."""
        with self._lock:
            for item in self._items.values():
                if item.opportunity_id == opportunity_id:
                    return item
            return None

    def update(self, req_id: str, updates: Dict[str, Any]) -> Optional[RequirementAnalysis]:
        """Update an existing RequirementAnalysis record."""
        with self._lock:
            if req_id not in self._items:
                return None
            item = self._items[req_id]
            for key, val in updates.items():
                if hasattr(item, key) and val is not None:
                    setattr(item, key, val)
            item.updated_at = datetime.now(timezone.utc).isoformat()
            item.status = "UPDATED"
            self._items[req_id] = item
            logger.debug("Updated RequirementAnalysis record", req_id=req_id)
            return item

    def delete(self, req_id: str) -> bool:
        """Delete a RequirementAnalysis record by ID."""
        with self._lock:
            if req_id in self._items:
                del self._items[req_id]
                logger.info("Deleted RequirementAnalysis record", req_id=req_id)
                return True
            return False

    def list_all(self) -> List[RequirementAnalysis]:
        """Return list of all RequirementAnalysis records."""
        with self._lock:
            return list(self._items.values())

    def count(self) -> int:
        """Return total count of RequirementAnalysis records."""
        with self._lock:
            return len(self._items)

    def clear(self) -> None:
        """Clear all RequirementAnalysis records."""
        with self._lock:
            self._items.clear()

    def search_and_filter(
        self,
        filters: RequirementFilterSchema,
        page: int = 1,
        limit: int = 10,
        sort_by: str = "created_at",
        order: str = "desc"
    ) -> PaginatedRequirementResponse:
        """Filter, search, sort, and paginate RequirementAnalysis records."""
        with self._lock:
            items = list(self._items.values())

            # 1. Text Search Filter (q parameter)
            if filters.q:
                q_term = filters.q.lower().strip()
                items = [
                    i for i in items
                    if q_term in i.project_summary.lower()
                    or any(q_term in d.lower() for d in i.deliverables)
                    or any(q_term in s.lower() for s in i.required_skills)
                    or any(q_term in t.lower() for t in i.suggested_tech_stack)
                ]

            # 2. Risk Level Filter
            if filters.risk_level:
                items = [i for i in items if i.risk_level.upper() == filters.risk_level.upper()]

            # 3. Opportunity ID Filter
            if filters.opportunity_id:
                items = [i for i in items if i.opportunity_id == filters.opportunity_id]

            # 4. Complexity Threshold Filter
            if filters.max_complexity is not None:
                items = [i for i in items if i.complexity_score <= filters.max_complexity]

            # 5. Confidence Threshold Filter
            if filters.min_confidence is not None:
                items = [i for i in items if i.confidence_score >= filters.min_confidence]

            # 6. Required Skill Filter
            if filters.required_skill:
                skill_term = filters.required_skill.lower().strip()
                items = [i for i in items if any(skill_term in s.lower() for s in i.required_skills)]

            # 7. Tech Stack Filter
            if filters.tech_stack:
                tech_term = filters.tech_stack.lower().strip()
                items = [i for i in items if any(tech_term in t.lower() for t in i.suggested_tech_stack)]

            # 8. Sorting
            reverse = (order.lower() == "desc")
            def sort_key(item: RequirementAnalysis):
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

            return PaginatedRequirementResponse(
                items=page_items,
                total=total,
                page=page,
                limit=limit,
                pages=total_pages
            )

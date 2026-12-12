"""
AI Money Machine OS (AMMOS) - Workflow Engine Service
Version: 1.0
Orchestrates 11-State Universal Machine, Redis Queue Dispatching (Q1-Q7), and Execution Telemetry.
"""

import uuid
from typing import Optional, Dict, Any, List
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.models.workflow import Workflow, WorkflowStep, WorkflowTask, WorkflowLog
from backend.constants import WorkflowState, QueueCategory
from backend.exceptions import WorkflowExecutionError, ResourceNotFoundError
from backend.logging import logger, get_correlation_id


class WorkflowService:
    """Service orchestrating Workflow state transitions, tasks, and queue routing."""

    def __init__(self, db_session: AsyncSession):
        self.db = db_session

    async def create_workflow(
        self,
        name: str,
        workflow_type: str,
        department_id: uuid.UUID,
        payload: Optional[dict] = None,
        priority: str = "NORMAL",
    ) -> Workflow:
        """Create and queue a new Master Workflow instance."""
        corr_id = get_correlation_id()
        
        wf = Workflow(
            correlation_id=corr_id,
            department_id=department_id,
            name=name,
            workflow_type=workflow_type,
            state=WorkflowState.CREATED.value,
            priority=priority,
            payload=payload or {},
        )
        self.db.add(wf)
        await self.db.flush()

        # Log creation event
        log_entry = WorkflowLog(
            workflow_id=wf.id,
            event="WORKFLOW_CREATED",
            log_level="INFO",
            message=f"Workflow '{name}' created with correlation ID {corr_id}",
            details={"workflow_type": workflow_type, "priority": priority},
        )
        self.db.add(log_entry)
        await self.db.flush()

        logger.info("Workflow created successfully", workflow_id=str(wf.id), correlation_id=corr_id)
        return wf

    async def transition_state(self, workflow_id: uuid.UUID, new_state: WorkflowState, reason: str) -> Workflow:
        """Execute state machine transition with audit logging."""
        stmt = select(Workflow).where(Workflow.id == workflow_id)
        result = await self.db.execute(stmt)
        wf = result.scalar_one_or_none()

        if not wf:
            raise ResourceNotFoundError(resource_type="Workflow", resource_id=workflow_id)

        old_state = wf.state
        wf.state = new_state.value
        wf.updated_at = datetime.utcnow()

        log_entry = WorkflowLog(
            workflow_id=wf.id,
            event="STATE_TRANSITION",
            log_level="INFO",
            message=f"State transitioned from {old_state} to {new_state.value}. Reason: {reason}",
            details={"old_state": old_state, "new_state": new_state.value, "reason": reason},
        )
        self.db.add(log_entry)
        await self.db.flush()

        logger.info("Workflow state transitioned", workflow_id=str(workflow_id), new_state=new_state.value)
        return wf

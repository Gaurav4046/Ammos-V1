"""
AI Money Machine OS (AMMOS) - Enterprise Base AI Agent & Dynamic Runtime Engine
Version: 1.2 (Strict Telemetry, Cost Optimization & Single Inheritance Engine)
Implements Rule 1: Reusable Agent Runtime Engine for ~220 Logical Roles.
Implements Rule 2: Single BaseAgent Inheritance.
Implements Rule 7: Execution Telemetry (Correlation ID, Workflow ID, Prompt Version, Provider, Time, Tokens, Cost).
"""

import uuid
import time
from typing import Dict, Any, Optional, List
from datetime import datetime
from pydantic import BaseModel, Field
from backend.core.ai_router import ai_router, BaseAIProvider
from backend.logging import logger, get_correlation_id


class AgentMetadata(BaseModel):
    """Logical Agent Role Metadata Definition"""
    agent_id: str
    name: str
    department_code: str
    authority_tier: int = Field(ge=1, le=5)  # Tier 1 Read-Only to Tier 5 Executive Authority
    description: str
    prompt_id: str
    prompt_version: str = "1.0.0"
    capabilities: List[str] = []
    max_tokens: int = 4096
    temperature: float = 0.7


class ExecutionTelemetry(BaseModel):
    """Telemetry data generated on every AI execution (Rule 7)"""
    correlation_id: str
    workflow_id: Optional[str] = None
    agent_id: str
    prompt_version: str
    ai_provider: str
    execution_time_ms: float
    token_usage: Dict[str, int] = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
    estimated_cost_usd: float = 0.0  # 0.0 for Local Ollama / Free drivers


class BaseAgent:
    """Master Single Base Class for all ~220 Logical AI Agents across 19 AMMOS Departments."""

    def __init__(self, metadata: AgentMetadata, ai_provider: Optional[BaseAIProvider] = None):
        self.metadata = metadata
        self.ai_provider = ai_provider or ai_router.get_provider()
        self.session_memory: Dict[str, Any] = {}

    async def execute_task(
        self,
        task_name: str,
        input_context: Dict[str, Any],
        system_prompt: str,
        workflow_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Execute logical task with execution telemetry and cost tracking."""
        start_time = time.perf_counter()
        corr_id = get_correlation_id()

        logger.info(
            "Dynamic Agent Runtime executing task",
            agent_id=self.metadata.agent_id,
            logical_role=self.metadata.name,
            task=task_name,
            correlation_id=corr_id,
        )

        prompt = f"Task: {task_name}\nContext: {input_context}"

        # Generate text via Provider Interface
        raw_output = await self.ai_provider.generate_text(
            prompt=prompt,
            system_prompt=system_prompt,
        )

        execution_time_ms = round((time.perf_counter() - start_time) * 1000, 2)

        is_fallback = isinstance(raw_output, str) and raw_output.startswith("[OFFLINE_FALLBACK]")
        ai_driver = "offline_fallback" if is_fallback else "ollama_live"

        # Telemetry generation
        telemetry = ExecutionTelemetry(
            correlation_id=corr_id,
            workflow_id=workflow_id,
            agent_id=self.metadata.agent_id,
            prompt_version=self.metadata.prompt_version,
            ai_provider=f"{getattr(self.ai_provider, 'provider_name', 'Ollama (Local)')} [{ai_driver}]",
            execution_time_ms=execution_time_ms,
            token_usage={"prompt_tokens": len(prompt) // 4, "completion_tokens": len(raw_output) // 4, "total_tokens": (len(prompt) + len(raw_output)) // 4},
            estimated_cost_usd=0.0000,  # Local Ollama / Free Driver
        )

        logger.info(
            "Task execution completed with telemetry",
            agent_id=self.metadata.agent_id,
            time_ms=execution_time_ms,
            ai_driver=ai_driver,
            cost_usd=telemetry.estimated_cost_usd,
        )

        return {
            "agent_id": self.metadata.agent_id,
            "task_name": task_name,
            "status": "COMPLETED",
            "ai_driver": ai_driver,
            "output": raw_output,
            "telemetry": telemetry.model_dump(),
        }

"""
AI Money Machine OS (AMMOS) v2 - Wave 3 Requirement Manager Orchestrator
Central orchestrator enforcing Wave 3 requirements and deep integration with Wave 1 & Wave 2 modules.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import structlog

from backend.core.module_lifecycle import IModuleLifecycle
from backend.core.event_bus import event_bus
from backend.core.queue_foundation import queue_foundation, QueuePriority
from backend.core.master_brain import master_brain
from backend.core.agent_registry import agent_registry
from backend.core.memory_layer import memory_layer
from backend.core.protocol import AgentMessage, MessageType, MessagePriority, MessagePayload

from backend.opportunity.manager import opportunity_manager
from backend.requirement.models import (
    RequirementInput,
    RequirementInputType,
    RequirementAnalysis,
    AnalyzeRequirementRequestSchema
)
from backend.requirement.parsers import RequirementParser
from backend.requirement.engines import (
    ScopeDetectionEngine,
    SkillDetectionEngine,
    TechnologyDetectionEngine,
    ComplexityEstimator,
    TimeEstimator,
    CostEstimator,
    RiskEstimator
)
from backend.requirement.repository import RequirementRepository

logger = structlog.get_logger("ammos.requirement.manager")


class RequirementManager(IModuleLifecycle):
    """Central Orchestrator for Wave 3 Requirement Intelligence Engine."""

    def __init__(self):
        self.repository = RequirementRepository()
        self.parser = RequirementParser()
        self.scope_engine = ScopeDetectionEngine()
        self.skill_engine = SkillDetectionEngine()
        self.tech_engine = TechnologyDetectionEngine()
        self.complexity_estimator = ComplexityEstimator()
        self.time_estimator = TimeEstimator()
        self.cost_estimator = CostEstimator()
        self.risk_estimator = RiskEstimator()

        self._initialized: bool = False
        self._running: bool = False
        self._analyzed_count: int = 0

    @property
    def module_name(self) -> str:
        return "RequirementManager"

    async def initialize(self) -> None:
        self._initialized = True
        logger.info("RequirementManager initialized")

    async def start(self) -> None:
        self._running = True
        logger.info("RequirementManager active")

    async def stop(self) -> None:
        self._running = False
        self.repository.clear()
        logger.info("RequirementManager stopped and repository cleared")

    async def analyze_requirement(self, request: AnalyzeRequirementRequestSchema) -> RequirementAnalysis:
        """Analyze raw requirement specification into a normalized RequirementAnalysis record."""
        # 1. Opportunity Engine Lookup Integration
        opportunity_id = request.opportunity_id
        if not opportunity_id and request.input_type == RequirementInputType.OPPORTUNITY and isinstance(request.content, str):
            opportunity_id = request.content

        opp_budget = None
        if opportunity_id:
            opp_item = opportunity_manager.repository.get_by_id(opportunity_id)
            if opp_item:
                opp_budget = opp_item.estimated_budget
                if isinstance(request.content, str) and request.content == opportunity_id:
                    request.content = {
                        "title": opp_item.title,
                        "description": opp_item.description,
                        "category": opp_item.category,
                        "required_skills": opp_item.required_skills,
                        "estimated_budget": opp_item.estimated_budget,
                        "metadata": opp_item.metadata
                    }

        # 2. Parse Raw Input Envelope
        req_input = RequirementInput(
            input_type=request.input_type,
            content=request.content,
            title=request.title,
            opportunity_id=opportunity_id,
            budget_hint=request.budget_hint or opp_budget,
            metadata=request.metadata or {}
        )
        text, title, budget_hint, meta = self.parser.parse(req_input)

        # 3. Detect Scope, Deliverables, and WBS Tasks
        summary, deliverables, wbs_tasks = self.scope_engine.detect_scope(text, title)

        # 4. Detect Skills & Tech Stack
        skills = self.skill_engine.detect_skills(text)
        tech_stack = self.tech_engine.detect_tech_stack(text, skills)

        # 5. Estimate Complexity, Time, Cost & Risk Metrics
        complexity = self.complexity_estimator.estimate_complexity(wbs_tasks, skills, tech_stack)
        time_hours = self.time_estimator.estimate_time(wbs_tasks, complexity)
        cost, profit = self.cost_estimator.estimate_cost(time_hours, budget_hint)
        risk_level, confidence, missing_info, questions, strategy = self.risk_estimator.estimate_risk(
            text, budget_hint, complexity, profit
        )

        now_iso = datetime.now(timezone.utc).isoformat()

        # 6. Build Normalized RequirementAnalysis Record
        analysis = RequirementAnalysis(
            opportunity_id=opportunity_id,
            project_summary=summary,
            wbs=wbs_tasks,
            deliverables=deliverables,
            required_skills=skills,
            suggested_tech_stack=tech_stack,
            estimated_time=time_hours,
            estimated_cost=cost,
            estimated_profit=profit,
            risk_level=risk_level,
            complexity_score=complexity,
            confidence_score=confidence,
            missing_information=missing_info,
            questions_for_client=questions,
            recommended_execution_strategy=strategy,
            status="ANALYZED",
            created_at=now_iso,
            updated_at=now_iso
        )

        # 7. Save in Repository
        self.repository.save(analysis)
        self._analyzed_count += 1

        # --- WAVE 1 INTEGRATIONS ---

        # Integration 1: Memory Layer Storage
        memory_layer.working_memory.set(
            key=analysis.id,
            value=analysis.model_dump(),
            ttl_seconds=3600,
            namespace="requirements"
        )
        memory_layer.long_term_memory.save_entity("requirement_analysis", analysis.id, analysis.model_dump())

        # Integration 2: Agent Registry Skill Match Check
        for skill in skills:
            matching_agents = agent_registry.find_agents_by_capability(skill)
            if matching_agents:
                logger.debug("Skill capability check passed for agent", skill=skill, count=len(matching_agents))

        # Integration 3: Master Brain Decision Evaluation
        master_brain.decision_coordinator.evaluate_project_acquisition(
            stated_budget=budget_hint or (cost + profit),
            estimated_hours=time_hours,
            risk_factor=0.2 if risk_level == "LOW" else 0.4,
            ambiguity_score=0.1 if len(missing_info) == 0 else 0.3
        )

        # Integration 4: Event Bus Publishing
        event_msg = AgentMessage(
            correlation_id=f"req_corr_{analysis.id}",
            sender_id="RequirementManager",
            message_type=MessageType.EVENT,
            priority=MessagePriority.HIGH if risk_level == "CRITICAL" else MessagePriority.NORMAL,
            payload=MessagePayload(
                action="REQUIREMENT_ANALYZED",
                data={"analysis_id": analysis.id, "opportunity_id": opportunity_id, "risk_level": risk_level}
            )
        )
        await event_bus.publish("REQUIREMENT_ANALYZED", event_msg)

        # Integration 5: Queue Foundation Task Push
        target_priority = QueuePriority.Q1_EXECUTIVE if risk_level == "CRITICAL" else QueuePriority.Q2_INGESTION
        await queue_foundation.push_task(
            priority=target_priority,
            task_name="process_requirement_wbs",
            payload={"analysis_id": analysis.id, "summary": summary},
            correlation_id=f"req_corr_{analysis.id}"
        )

        logger.info("Successfully analyzed requirement specification", req_id=analysis.id, risk_level=risk_level, hours=time_hours)
        return analysis

    async def reanalyze_requirement(self, req_id: str) -> Optional[RequirementAnalysis]:
        """Re-analyze an existing requirement analysis record."""
        existing = self.repository.get_by_id(req_id)
        if not existing:
            return None

        # Re-estimate pipeline
        budget_hint = existing.estimated_cost + existing.estimated_profit
        req_input = RequirementInput(
            input_type=RequirementInputType.PLAIN_TEXT,
            content=existing.project_summary,
            opportunity_id=existing.opportunity_id,
            budget_hint=budget_hint
        )
        text, title, budget_hint, meta = self.parser.parse(req_input)
        summary, deliverables, wbs_tasks = self.scope_engine.detect_scope(text, title)
        skills = self.skill_engine.detect_skills(text)
        tech_stack = self.tech_engine.detect_tech_stack(text, skills)
        complexity = self.complexity_estimator.estimate_complexity(wbs_tasks, skills, tech_stack)
        time_hours = self.time_estimator.estimate_time(wbs_tasks, complexity)
        cost, profit = self.cost_estimator.estimate_cost(time_hours, budget_hint)
        risk_level, confidence, missing_info, questions, strategy = self.risk_estimator.estimate_risk(
            text, budget_hint, complexity, profit
        )

        existing.project_summary = summary
        existing.wbs = wbs_tasks
        existing.deliverables = deliverables
        existing.required_skills = skills
        existing.suggested_tech_stack = tech_stack
        existing.estimated_time = time_hours
        existing.estimated_cost = cost
        existing.estimated_profit = profit
        existing.risk_level = risk_level
        existing.complexity_score = complexity
        existing.confidence_score = confidence
        existing.missing_information = missing_info
        existing.questions_for_client = questions
        existing.recommended_execution_strategy = strategy
        existing.status = "RE_ANALYZED"

        updated = self.repository.save(existing)

        # Event Bus publish
        event_msg = AgentMessage(
            correlation_id=f"req_re_{req_id}",
            sender_id="RequirementManager",
            message_type=MessageType.EVENT,
            payload=MessagePayload(
                action="REQUIREMENT_REANALYZED",
                data={"analysis_id": req_id}
            )
        )
        await event_bus.publish("REQUIREMENT_REANALYZED", event_msg)

        logger.info("Re-analyzed requirement specification in-place", req_id=req_id)
        return updated

    async def update_analysis(self, req_id: str, updates: Dict[str, Any]) -> Optional[RequirementAnalysis]:
        """Update fields of an existing RequirementAnalysis record."""
        updated = self.repository.update(req_id, updates)
        if not updated:
            return None

        event_msg = AgentMessage(
            correlation_id=f"req_upd_{req_id}",
            sender_id="RequirementManager",
            message_type=MessageType.EVENT,
            payload=MessagePayload(
                action="REQUIREMENT_UPDATED",
                data={"analysis_id": req_id}
            )
        )
        await event_bus.publish("REQUIREMENT_UPDATED", event_msg)

        logger.info("Updated requirement analysis", req_id=req_id)
        return updated

    async def delete_analysis(self, req_id: str) -> bool:
        """Delete a RequirementAnalysis record by ID."""
        deleted = self.repository.delete(req_id)
        if deleted:
            event_msg = AgentMessage(
                correlation_id=f"req_del_{req_id}",
                sender_id="RequirementManager",
                message_type=MessageType.EVENT,
                payload=MessagePayload(
                    action="REQUIREMENT_DELETED",
                    data={"analysis_id": req_id}
                )
            )
            await event_bus.publish("REQUIREMENT_DELETED", event_msg)
            logger.info("Deleted requirement analysis", req_id=req_id)
            return True
        return False

    def get_health(self) -> Dict[str, Any]:
        """Return RequirementManager operational health report."""
        items = self.repository.list_all()
        risk_counts = {}
        for item in items:
            r = item.risk_level
            risk_counts[r] = risk_counts.get(r, 0) + 1

        return {
            "status": "HEALTHY" if self._initialized and self._running else "UNINITIALIZED",
            "total_requirements_analyzed": len(items),
            "analyzed_counter": self._analyzed_count,
            "risk_distribution": risk_counts
        }


# Global RequirementManager Singleton
requirement_manager = RequirementManager()

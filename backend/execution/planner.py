"""
AI Money Machine OS (AMMOS) v2 - Wave 5 Execution Planner
Generates structured task execution plans across the 5 core execution types.
"""

from typing import Dict, Any, List, Optional
import structlog

from backend.execution.models import (
    ExecutionPlan,
    ExecutionTask,
    ExecutionType
)

logger = structlog.get_logger("ammos.execution.planner")


class ExecutionPlanner:
    """Generates execution plans with task DAG breakdowns for supported execution types."""

    def build_plan(
        self,
        title: str,
        execution_type: ExecutionType,
        proposal_id: Optional[str] = None,
        requirement_id: Optional[str] = None,
        custom_tasks: Optional[List[Dict[str, Any]]] = None
    ) -> ExecutionPlan:
        """Construct ExecutionPlan for specified domain type."""
        tasks = []

        if custom_tasks:
            for idx, t in enumerate(custom_tasks, 1):
                tasks.append(
                    ExecutionTask(
                        name=t.get("name", f"Task {idx}"),
                        description=t.get("description", f"Execute step {idx}"),
                        assigned_skill=t.get("assigned_skill", "software_engineering")
                    )
                )
        elif execution_type == ExecutionType.WEBSITE_PROJECT:
            tasks = [
                ExecutionTask(name="Architecture Blueprint & DB Schema", description="Design system architecture, API specs, and DB models", assigned_skill="architecture"),
                ExecutionTask(name="Core Backend API Microservice", description="Develop FastAPI endpoints and business logic", assigned_skill="backend"),
                ExecutionTask(name="Responsive UI Dashboard Component", description="Build React/Next.js frontend user interface", assigned_skill="frontend"),
                ExecutionTask(name="Automated QA Validation Test Suite", description="Implement unit, integration, and E2E tests", assigned_skill="qa"),
                ExecutionTask(name="Cloud Container Deployment", description="Package Docker container and deploy infrastructure", assigned_skill="devops")
            ]
        elif execution_type == ExecutionType.PYTHON_AUTOMATION:
            tasks = [
                ExecutionTask(name="Automation Script Specification", description="Detail data models and bot logic flow", assigned_skill="python"),
                ExecutionTask(name="Scraping & Data Processing Engine", description="Develop HTTP scraping and parsing handlers", assigned_skill="python"),
                ExecutionTask(name="Async Worker Queue Pool", description="Build asyncio queue processing pool", assigned_skill="asyncio"),
                ExecutionTask(name="Error Handling & Retry Handlers", description="Implement exponential backoff and error recovery", assigned_skill="python"),
                ExecutionTask(name="Delivery Package & CLI Wrapper", description="Package wheel script and documentation", assigned_skill="devops")
            ]
        elif execution_type == ExecutionType.CONTENT_WRITING:
            tasks = [
                ExecutionTask(name="Niche Topic & Keyword Research", description="Identify high-volume keywords and search intent", assigned_skill="content"),
                ExecutionTask(name="SEO Article Structure Outline", description="Build H1-H3 heading hierarchy and key takeaways", assigned_skill="seo"),
                ExecutionTask(name="Technical Content Drafting", description="Draft comprehensive long-form article", assigned_skill="content"),
                ExecutionTask(name="Copy Editing & Grammar Pass", description="Review tone, readability, and grammar", assigned_skill="content"),
                ExecutionTask(name="Multi-Format Export & Formatting", description="Format output as Markdown, HTML, and PDF", assigned_skill="content")
            ]
        elif execution_type == ExecutionType.SEO_WORK:
            tasks = [
                ExecutionTask(name="Technical Site Audit", description="Scan site for broken links, speed, and indexing", assigned_skill="seo"),
                ExecutionTask(name="Keyword & Competitor Strategy", description="Map target keywords to URLs", assigned_skill="seo"),
                ExecutionTask(name="On-Page Meta & Schema Markup", description="Optimize title tags, meta descriptions, and JSON-LD", assigned_skill="seo"),
                ExecutionTask(name="Backlink Outreach Blueprint", description="Generate guest post and backlink strategy", assigned_skill="seo"),
                ExecutionTask(name="Performance Analytics Report", description="Compile organic growth report", assigned_skill="analytics")
            ]
        elif execution_type == ExecutionType.CANVA_DESIGN:
            tasks = [
                ExecutionTask(name="Brand Style Guide Setup", description="Define color palette, typography, and logo placement", assigned_skill="design"),
                ExecutionTask(name="Canva Template Design", description="Create customizable master template layouts", assigned_skill="canva"),
                ExecutionTask(name="Graphic Asset Rendering", description="Generate vector graphics and image elements", assigned_skill="design"),
                ExecutionTask(name="High-Res PDF/PNG Export", description="Render high-resolution print and web assets", assigned_skill="canva"),
                ExecutionTask(name="Digital Asset Delivery Bundle", description="Package asset archive and shareable template link", assigned_skill="design")
            ]

        plan = ExecutionPlan(
            execution_type=execution_type,
            proposal_id=proposal_id,
            requirement_id=requirement_id,
            title=title,
            tasks=tasks
        )

        logger.info("Generated ExecutionPlan", title=title, type=execution_type.value, task_count=len(tasks))
        return plan

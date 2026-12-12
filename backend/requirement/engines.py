"""
AI Money Machine OS (AMMOS) v2 - Wave 3 Requirement Detection & Estimation Engines
Implements Scope, Skill, Technology Detection, and Complexity, Time, Cost, and Risk Estimators.
"""

from typing import Dict, Any, List, Optional, Tuple
import re
import structlog

from backend.requirement.models import WBSTask

logger = structlog.get_logger("ammos.requirement.engines")


class ScopeDetectionEngine:
    """Extracts executive project summary, deliverables, and Work Breakdown Structure (WBS)."""

    def detect_scope(self, text: str, title: str) -> Tuple[str, List[str], List[WBSTask]]:
        """Return Tuple[project_summary, deliverables, wbs_tasks]."""
        summary = f"Project '{title}' scope covers full-lifecycle implementation based on provided specification."
        text_lower = text.lower()

        deliverables = [
            f"Production-ready codebase for {title}",
            "Automated unit & integration test suite",
            "Technical architecture and API documentation"
        ]

        if "landing" in text_lower or "web" in text_lower or "frontend" in text_lower:
            deliverables.append("Responsive UI component dashboard")
        if "api" in text_lower or "backend" in text_lower or "fastapi" in text_lower:
            deliverables.append("RESTful API microservice endpoints")
        if "stripe" in text_lower or "payment" in text_lower:
            deliverables.append("Secure payment gateway integration")

        wbs_tasks = [
            WBSTask(
                name="Requirements & Architecture Blueprint",
                description="Detail system requirements, API specifications, and database schemas.",
                estimated_hours=4.0,
                assigned_skill="architecture"
            ),
            WBSTask(
                name="Core Microservice & API Implementation",
                description="Build backend business logic, database connectors, and API endpoints.",
                estimated_hours=12.0,
                dependencies=["wbs_1"],
                assigned_skill="backend"
            ),
            WBSTask(
                name="Frontend & User Interface Development",
                description="Develop user-facing components, state management, and responsive layouts.",
                estimated_hours=10.0,
                dependencies=["wbs_2"],
                assigned_skill="frontend"
            ),
            WBSTask(
                name="Automated Testing & QA Validation",
                description="Implement unit, integration, and E2E validation test suites.",
                estimated_hours=6.0,
                dependencies=["wbs_3"],
                assigned_skill="qa"
            ),
            WBSTask(
                name="Deployment & Final Delivery Packaging",
                description="Package application containers and orchestrate client delivery.",
                estimated_hours=4.0,
                dependencies=["wbs_4"],
                assigned_skill="devops"
            )
        ]

        logger.debug("Scope detection completed", title=title, wbs_count=len(wbs_tasks))
        return summary, deliverables, wbs_tasks


class SkillDetectionEngine:
    """Identifies required technical and domain skills from requirement text."""

    KNOWN_SKILLS = {
        "python": "Python",
        "fastapi": "FastAPI",
        "react": "React",
        "nextjs": "Next.js",
        "typescript": "TypeScript",
        "javascript": "JavaScript",
        "postgres": "PostgreSQL",
        "postgresql": "PostgreSQL",
        "sqlite": "SQLite",
        "stripe": "Stripe API",
        "docker": "Docker",
        "pytest": "Pytest",
        "canva": "Canva Templates",
        "design": "Graphic Design",
        "pdf": "PDF Processing",
        "scraping": "Web Scraping",
        "asyncio": "AsyncIO",
        "playwright": "Playwright",
        "telegram": "Telegram Bot API"
    }

    def detect_skills(self, text: str) -> List[str]:
        """Detect and normalize technical skills from text."""
        found = set()
        text_lower = text.lower()

        for key, name in self.KNOWN_SKILLS.items():
            if re.search(r"\b" + re.escape(key) + r"\b", text_lower):
                found.add(name)

        if not found:
            found.add("Software Engineering")

        result = sorted(list(found))
        logger.debug("Skill detection completed", count=len(result), skills=result)
        return result


class TechnologyDetectionEngine:
    """Identifies and recommends optimal tech stack frameworks and tools."""

    def detect_tech_stack(self, text: str, detected_skills: List[str]) -> List[str]:
        """Recommend technology stack list."""
        stack = set()
        text_lower = text.lower()

        if "python" in text_lower or "FastAPI" in detected_skills:
            stack.add("Python 3.11")
            stack.add("FastAPI Framework")
            stack.add("Uvicorn ASGI Server")

        if "react" in text_lower or "next" in text_lower or "Next.js" in detected_skills:
            stack.add("Next.js 14 Framework")
            stack.add("React 18")
            stack.add("TailwindCSS")

        if "stripe" in text_lower or "Stripe API" in detected_skills:
            stack.add("Stripe Billing SDK")

        if "postgres" in text_lower or "PostgreSQL" in detected_skills:
            stack.add("PostgreSQL 16")
            stack.add("SQLAlchemy 2.0 Async")

        if not stack:
            stack.update(["Python 3.11", "FastAPI Framework", "Pytest Suite", "Docker"])

        stack.add("Pytest Testing Suite")
        result = sorted(list(stack))
        logger.debug("Tech stack detection completed", count=len(result))
        return result


class ComplexityEstimator:
    """Calculates complexity score (0.0 to 10.0) from WBS count, skills, and dependencies."""

    def estimate_complexity(self, wbs_tasks: List[WBSTask], skills: List[str], tech_stack: List[str]) -> float:
        """Compute complexity score 0.0 - 10.0."""
        wbs_score = min(4.0, len(wbs_tasks) * 0.8)
        skill_score = min(3.0, len(skills) * 0.6)
        tech_score = min(3.0, len(tech_stack) * 0.5)

        total = round(min(10.0, max(0.5, wbs_score + skill_score + tech_score)), 2)
        logger.debug("Complexity estimated", score=total)
        return total


class TimeEstimator:
    """Computes total development effort in hours from WBS tasks and complexity."""

    def estimate_time(self, wbs_tasks: List[WBSTask], complexity_score: float) -> float:
        """Return total estimated hours."""
        base_hours = sum(t.estimated_hours for t in wbs_tasks)
        # Apply complexity multiplier (0.5 complexity -> 1.05x; 8.0 complexity -> 1.40x)
        multiplier = 1.0 + (complexity_score * 0.05)
        total_hours = round(base_hours * multiplier, 2)
        logger.debug("Time estimated", hours=total_hours)
        return total_hours


class CostEstimator:
    """Calculates estimated internal cost and net profit based on effort hours and budget."""

    def estimate_cost(self, total_hours: float, budget_hint: Optional[float] = None, base_rate: float = 50.0) -> Tuple[float, float]:
        """Return Tuple[estimated_cost, estimated_profit]."""
        cost = round(total_hours * base_rate, 2)
        if budget_hint and budget_hint > 0:
            profit = round(budget_hint - cost, 2)
        else:
            # 50% target margin standard
            budget_derived = cost / 0.50
            profit = round(budget_derived - cost, 2)

        logger.debug("Cost estimated", cost=cost, profit=profit)
        return cost, profit


class RiskEstimator:
    """Evaluates risk level, confidence score, missing info, client questions, and execution strategy."""

    def estimate_risk(
        self,
        text: str,
        budget_hint: Optional[float],
        complexity_score: float,
        estimated_profit: float
    ) -> Tuple[str, float, List[str], List[str], str]:
        """
        Return Tuple[risk_level, confidence_score, missing_information, questions_for_client, recommended_strategy].
        """
        missing_info = []
        questions = []

        if len(text.strip()) < 100:
            missing_info.append("Detailed user stories and functional acceptance criteria are minimal.")
            questions.append("Could you provide detailed user journeys or wireframe mockups?")

        if not budget_hint:
            missing_info.append("Target budget not explicitly specified in input text.")
            questions.append("What is your allocated budget range and desired completion deadline?")

        # Determine Risk Level
        if complexity_score > 7.5 or estimated_profit < 0:
            risk_level = "CRITICAL"
        elif complexity_score > 5.5 or len(missing_info) >= 2:
            risk_level = "HIGH"
        elif complexity_score > 3.5 or len(missing_info) == 1:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"

        # Calculate Confidence Score (0.0 - 1.0)
        penalty = len(missing_info) * 0.15
        confidence = round(max(0.2, min(1.0, 0.95 - penalty)), 2)

        # Recommended Execution Strategy
        if risk_level in ("HIGH", "CRITICAL"):
            strategy = "HUMAN_APPROVAL_GATED_PIPELINE"
        elif complexity_score > 4.0:
            strategy = "MULTI_AGENT_WORKER_POOL"
        else:
            strategy = "AUTONOMOUS_EXPRESS_PIPELINE"

        logger.debug("Risk evaluation completed", risk_level=risk_level, confidence=confidence)
        return risk_level, confidence, missing_info, questions, strategy

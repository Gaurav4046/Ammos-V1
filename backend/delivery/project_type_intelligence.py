"""
AI Money Machine OS (AMMOS) v2 - Project Type Intelligence Engine (Module 2)
Detects project category across 16 specialized domains and generates domain-specific delivery workflows.
"""

from typing import Dict, Any, List
import structlog

from backend.delivery.models import ProjectType

logger = structlog.get_logger("ammos.delivery.project_type_intelligence")


class ProjectTypeIntelligenceEngine:
    """Enterprise Project Type Intelligence Engine."""

    def detect_project_type(self, title: str, description: str = "") -> ProjectType:
        """Detect project type from title and description keywords."""
        text_lower = (title + " " + description).lower()

        if "ai agent" in text_lower or "llm" in text_lower or "multi-agent" in text_lower:
            return ProjectType.AI_AGENT
        elif "bot" in text_lower or "chatbot" in text_lower:
            return ProjectType.CHATBOT
        elif "python" in text_lower or "script" in text_lower or "automation" in text_lower:
            return ProjectType.PYTHON_AUTOMATION
        elif "api" in text_lower or "fastapi" in text_lower or "microservice" in text_lower:
            return ProjectType.API
        elif "seo" in text_lower or "backlink" in text_lower:
            return ProjectType.SEO
        elif "content" in text_lower or "copywriting" in text_lower:
            return ProjectType.CONTENT_WRITING
        elif "logo" in text_lower or "brand" in text_lower:
            return ProjectType.LOGO_BRANDING
        elif "canva" in text_lower or "banner" in text_lower:
            return ProjectType.CANVA_MARKETING
        elif "scrape" in text_lower or "etl" in text_lower or "crawler" in text_lower:
            return ProjectType.SCRAPER_ETL
        elif "dashboard" in text_lower or "analytics" in text_lower:
            return ProjectType.DASHBOARD
        elif "landing" in text_lower or "page" in text_lower:
            return ProjectType.LANDING_PAGE
        elif "mobile" in text_lower or "ios" in text_lower or "android" in text_lower:
            return ProjectType.DESKTOP_MOBILE_APP
        elif "app" in text_lower or "web" in text_lower or "saas" in text_lower:
            return ProjectType.WEB_APP

        return ProjectType.WEB_APP

    def generate_delivery_workflow(self, project_type: ProjectType) -> Dict[str, Any]:
        """Generate domain-specific delivery workflow template."""
        if project_type == ProjectType.AI_AGENT:
            return {
                "project_type": project_type.value,
                "recommended_stack": ["Python 3.11", "LangChain/LangGraph", "FastAPI", "Docker"],
                "milestones": [
                    "1. Architecture & Prompt Topology Design",
                    "2. Core Agent Tool Calling & Memory Layer",
                    "3. FastAPI REST Wrapper & Multi-Agent Routing",
                    "4. Load Testing & Hallucination QA Audit",
                    "5. Docker Container Deployment & Handover"
                ],
                "qa_checks": ["Prompt injection resistance", "Tool error recovery drill", "Latency benchmark (<2s)"],
                "deliverables": ["Agent Source Code", "Dockerfile & Compose", "OpenAPI Spec", "Usage Video Walkthrough"]
            }
        elif project_type == ProjectType.WEB_APP:
            return {
                "project_type": project_type.value,
                "recommended_stack": ["Next.js 14", "TailwindCSS", "FastAPI Backend", "PostgreSQL"],
                "milestones": [
                    "1. Wireframes & Responsive Design Token Setup",
                    "2. Next.js Page & Component Hierarchy Setup",
                    "3. Backend REST API Integration & Auth Setup",
                    "4. E2E Browser Testing & Lighthouse Audits",
                    "5. Vercel/Docker Deployment & Client Handover"
                ],
                "qa_checks": ["Lighthouse Score > 90", "Responsive Layout Math", "Zero Console Errors"],
                "deliverables": ["Full Source Repository", "Vercel Live Preview", "Deployment Manual"]
            }

        return {
            "project_type": project_type.value,
            "recommended_stack": ["Python 3.11", "FastAPI", "HTML/CSS"],
            "milestones": ["1. Requirements", "2. Core Build", "3. QA Verification", "4. Delivery Handover"],
            "qa_checks": ["Unit tests pass 100%", "No broken links"],
            "deliverables": ["Source Code Package", "README.md Guide"]
        }


# Singleton Instance
project_type_intelligence_engine = ProjectTypeIntelligenceEngine()

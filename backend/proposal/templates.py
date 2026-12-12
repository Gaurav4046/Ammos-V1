"""
AI Money Machine OS (AMMOS) v2 - Wave 4 Proposal Templates & Client Intake Engines
Provides domain template rendering, client intake context integration, missing info collection, and client question generation.
"""

from typing import Dict, Any, List, Optional
import structlog

from backend.core.memory_layer import memory_layer

logger = structlog.get_logger("ammos.proposal.templates")


class ClientIntakeManager:
    """Retrieves client historical profile and preferences from Memory Layer."""

    def get_client_intake_context(self, client_id: str) -> Dict[str, Any]:
        """Fetch client profile from ClientMemory."""
        profile = memory_layer.client_memory.get_client_profile(client_id)
        if not profile:
            profile = {
                "client_id": client_id,
                "preferred_stack": ["FastAPI", "React"],
                "interactions_count": 0,
                "notes": "New client account"
            }
        logger.debug("Fetched client intake context", client_id=client_id)
        return profile


class MissingInformationCollector:
    """Extracts scope gaps and underspecified items from requirement analysis."""

    def collect_missing_info(self, requirement_analysis: Dict[str, Any]) -> List[str]:
        """Extract missing information list."""
        missing = requirement_analysis.get("missing_information", [])
        if not missing:
            missing = ["Detailed production credentials to be provided upon project kickoff."]
        return missing


class ClientQuestionGenerator:
    """Formulates strategic questions for client to drive engagement and resolve ambiguity."""

    def generate_client_questions(self, requirement_analysis: Dict[str, Any]) -> List[str]:
        """Generate client questions list."""
        questions = requirement_analysis.get("questions_for_client", [])
        if not questions:
            questions = [
                "What is your target go-live deadline for initial user testing?",
                "Are there any specific third-party API integrations or compliance requirements?"
            ]
        return questions


class ProposalTemplateEngine:
    """Renders domain-specific proposal text sections across Web Dev, Python Automation, Digital Products, and AI Content."""

    def render_templates(self, title: str, category: str, project_summary: str, client_context: Dict[str, Any]) -> Dict[str, Any]:
        """Render tailored template sections."""
        cat_upper = category.upper()

        if "WEB" in cat_upper:
            exec_summary = f"We propose a high-performance web application solution for '{title}', built with modern API architecture and responsive design to maximize user conversion and operational efficiency."
            understanding = f"We understand your goal is to deliver a robust web platform. Solution aligns with summary: {project_summary}"
            assumptions = [
                "Client will provide branding assets and design guidelines.",
                "Staging environment will be hosted on AMMOS cloud infrastructure during development.",
                "Source code will be delivered via GitHub repository."
            ]
            exclusions = [
                "Third-party API subscription costs (e.g. Stripe, AWS fees).",
                "Ongoing monthly server hosting fees post 30-day warranty period."
            ]
        elif "PYTHON" in cat_upper or "AUTOMATION" in cat_upper:
            exec_summary = f"We propose an autonomous Python automation workflow for '{title}', eliminating manual effort and guaranteeing high-throughput data processing."
            understanding = f"We understand your operational requirement to automate workflows. Summary: {project_summary}"
            assumptions = [
                "Automation scripts will run in sandboxed Docker containers.",
                "Target site structure remains consistent during development phase."
            ]
            exclusions = [
                "CAPTCHA solver third-party API subscription credits.",
                "Proxy infrastructure costs."
            ]
        elif "DIGITAL" in cat_upper:
            exec_summary = f"We propose a premium digital product asset suite for '{title}', designed for immediate digital marketplace distribution."
            understanding = f"We understand your commercial objective to launch printable digital products. Summary: {project_summary}"
            assumptions = [
                "Deliverables will be provided in high-resolution PDF and Canva template links.",
                "Client holds full commercial distribution rights."
            ]
            exclusions = [
                "Physical printing or fulfillment services."
            ]
        else:
            exec_summary = f"We propose an enterprise software solution for '{title}' designed to achieve your strategic operational goals."
            understanding = f"We understand your core requirements: {project_summary}"
            assumptions = [
                "Requirements are frozen upon proposal acceptance.",
                "Development follows AMMOS standard agile milestones."
            ]
            exclusions = [
                "Unspecified custom integrations outside WBS scope."
            ]

        terms = [
            "50% upfront deposit upon proposal acceptance, 50% upon final delivery.",
            "Includes 30-day post-delivery bug-fix warranty.",
            "Client receives full proprietary rights to all code and deliverables upon final payment."
        ]

        call_to_action = "To proceed, approve this proposal card to authorize immediate milestone kickoff."

        return {
            "executive_summary": exec_summary,
            "client_understanding": understanding,
            "assumptions": assumptions,
            "exclusions": exclusions,
            "terms": terms,
            "call_to_action": call_to_action
        }

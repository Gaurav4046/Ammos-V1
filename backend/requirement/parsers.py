"""
AI Money Machine OS (AMMOS) v2 - Wave 3 Requirement Parser
Parses input requirements from 6 supported sources: Opportunity, Job Description, Client Message, Plain Text, Markdown, and JSON.
"""

from typing import Dict, Any, Tuple, Optional
import json
import re
import structlog

from backend.requirement.models import RequirementInput, RequirementInputType

logger = structlog.get_logger("ammos.requirement.parser")


class RequirementParser:
    """Multi-format parser converting Opportunity, Job Description, Client Message, Plain Text, Markdown, and JSON into normalized text & metadata."""

    def parse(self, raw_input: RequirementInput) -> Tuple[str, Optional[str], Optional[float], Dict[str, Any]]:
        """
        Parse raw input envelope.
        Returns Tuple[normalized_text, title, budget_hint, metadata].
        """
        content = raw_input.content
        input_type = raw_input.input_type
        title = raw_input.title
        budget_hint = raw_input.budget_hint
        meta = raw_input.metadata or {}

        # 1. OPPORTUNITY Input Type
        if input_type == RequirementInputType.OPPORTUNITY:
            if isinstance(content, dict):
                title = title or content.get("title", "Opportunity Requirement")
                budget_hint = budget_hint or content.get("estimated_budget") or content.get("budget")
                text = f"Title: {title}\nCategory: {content.get('category', '')}\nDescription: {content.get('description', '')}\nRequired Skills: {', '.join(content.get('required_skills', []))}"
                meta.update(content.get("metadata", {}))
            else:
                text = str(content)

        # 2. JSON Input Type
        elif input_type == RequirementInputType.JSON:
            try:
                if isinstance(content, str):
                    data = json.loads(content)
                elif isinstance(content, dict):
                    data = content
                else:
                    data = {}

                title = title or data.get("title") or data.get("name") or "JSON Requirement Specification"
                budget_hint = budget_hint or data.get("budget") or data.get("estimated_budget")
                desc = data.get("description") or data.get("summary") or json.dumps(data)
                skills = data.get("skills") or data.get("required_skills") or []
                if isinstance(skills, list):
                    skills_str = ", ".join(skills)
                else:
                    skills_str = str(skills)

                text = f"Title: {title}\nDescription: {desc}\nSkills: {skills_str}"
                meta.update({"parsed_json_keys": list(data.keys())})
            except Exception as e:
                logger.warning("Failed to parse JSON content, falling back to raw string", error=str(e))
                text = str(content)

        # 3. MARKDOWN Input Type
        elif input_type == RequirementInputType.MARKDOWN:
            raw_str = str(content)
            # Extract first # Header as title if not provided
            if not title:
                match = re.search(r"^#\s+(.+)$", raw_str, re.MULTILINE)
                if match:
                    title = match.group(1).strip()
            # Clean markdown symbols for NLP processing
            cleaned = re.sub(r"[#*`_\[\]()]", " ", raw_str)
            text = cleaned
            title = title or "Markdown Specification Document"

        # 4. JOB_DESCRIPTION Input Type
        elif input_type == RequirementInputType.JOB_DESCRIPTION:
            raw_str = str(content)
            title = title or "Job Description Requirements"
            text = f"Job Description:\n{raw_str}"

        # 5. CLIENT_MESSAGE Input Type
        elif input_type == RequirementInputType.CLIENT_MESSAGE:
            raw_str = str(content)
            title = title or "Client Brief Message"
            text = f"Client Communication Brief:\n{raw_str}"

        # 6. PLAIN_TEXT (Default)
        else:
            raw_str = str(content)
            title = title or "Technical Requirement Specification"
            text = raw_str

        logger.debug("Parsed requirement input", input_type=input_type.value, text_len=len(text), title=title)
        return text.strip(), title, budget_hint, meta

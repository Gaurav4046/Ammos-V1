"""
AI Money Machine OS (AMMOS) - Dynamic Prompt Loader & Context Engine
Version: 1.0
Loads Markdown prompt templates and enforces Context Priority:
Security -> Business Rules -> Executive Directives -> Workflow Context -> Department Context
"""

import os
import aiofiles
from typing import Dict, Any, Optional
from backend.logging import logger


class PromptLoader:
    """Dynamic Prompt Template Loader and Interpolator."""

    def __init__(self, base_directory: str = "prompts"):
        self.base_directory = base_directory

    async def load_prompt_template(self, relative_path: str, variables: Optional[Dict[str, Any]] = None) -> str:
        """Load Markdown prompt template file and interpolate template variables."""
        full_path = os.path.join(self.base_directory, relative_path)
        if not os.path.exists(full_path):
            logger.warning(f"Prompt template file '{full_path}' not found. Using default prompt.")
            return "Execute task according to AMMOS operational standards."

        async with aiofiles.open(full_path, "r", encoding="utf-8") as f:
            template_content = await f.read()

        if variables:
            for key, val in variables.items():
                template_content = template_content.replace(f"{{{key}}}", str(val))

        return template_content


# Global Prompt Loader Singleton
prompt_loader = PromptLoader()

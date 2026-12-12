"""
Regression Test for PromptLoader & aiofiles dependency import.
Ensures prompt_loader can be imported and initialized without ModuleNotFoundError.
"""

import pytest
import aiofiles
from agents.prompt_loader import prompt_loader, PromptLoader


def test_prompt_loader_import():
    assert prompt_loader is not None
    assert isinstance(prompt_loader, PromptLoader)


@pytest.mark.asyncio
async def test_prompt_loader_fallback():
    result = await prompt_loader.load_prompt_template("non_existent_template.md")
    assert isinstance(result, str)
    assert len(result) > 0

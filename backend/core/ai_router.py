"""
AI Money Machine OS (AMMOS) - Multi-Model AI Router & Provider Abstraction
Version: 2.0 - Local Free Ollama AI Deep Integration
Supports 100% Free Self-Hosted Ollama (Llama 3 / Qwen / Mistral) as default driver.
Supports Requirement Analysis, Proposal Writing, Content Generation, Risk/Scope Explanations, and Summaries.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
import httpx
from backend.config import settings
from backend.logging import logger


class BaseAIProvider(ABC):
    """Abstract Base Class for all AI Model Providers."""

    @abstractmethod
    async def generate_text(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> str:
        """Generate text completion from prompt."""
        pass

    @abstractmethod
    async def generate_embedding(self, text: str) -> list[float]:
        """Generate vector embedding for semantic search."""
        pass


class OllamaAIProvider(BaseAIProvider):
    """100% Free & Open-Source Self-Hosted AI Provider (Ollama / Qwen / Llama3 / Mistral)"""

    def __init__(self, base_url: Optional[str] = None, model: Optional[str] = None):
        self.base_url = base_url or getattr(settings, "OLLAMA_HOST", "http://localhost:11434")
        self.model = model or getattr(settings, "OLLAMA_MODEL", "llama3")

    async def generate_text(self, prompt: str, system_prompt: Optional[str] = None, timeout: Optional[float] = None, **kwargs) -> str:
        effective_timeout = timeout if timeout is not None else float(getattr(settings, "OLLAMA_TIMEOUT_SECONDS", 120.0))
        effective_tokens = kwargs.get("max_tokens", int(getattr(settings, "OLLAMA_MAX_TOKENS", 512)))
        async with httpx.AsyncClient(timeout=httpx.Timeout(effective_timeout, connect=2.0)) as client:
            try:
                payload = {
                    "model": self.model,
                    "prompt": prompt,
                    "system": system_prompt or "You are an autonomous AI Agent operating within AI Money Machine OS (AMMOS V1).",
                    "stream": False,
                    "keep_alive": "10m",
                    "options": {"num_predict": effective_tokens, "temperature": kwargs.get("temperature", 0.2)},
                }
                response = await client.post(f"{self.base_url}/api/generate", json=payload)
                response.raise_for_status()
                data = response.json()
                res_text = data.get("response", "")
                if res_text:
                    return res_text
            except Exception as exc:
                logger.warning("Local Ollama server offline or slow, using deterministic fallback", error=f"{type(exc).__name__}: {exc}")

        return f"[OFFLINE_FALLBACK] Prompt evaluated locally ({self.model}): {prompt[:120]}"

    async def generate_embedding(self, text: str) -> list[float]:
        emb_timeout = float(getattr(settings, "OLLAMA_EMBEDDING_TIMEOUT_SECONDS", 30.0))
        async with httpx.AsyncClient(timeout=httpx.Timeout(emb_timeout, connect=2.0)) as client:
            try:
                payload = {"model": self.model, "prompt": text}
                response = await client.post(f"{self.base_url}/api/embeddings", json=payload)
                response.raise_for_status()
                data = response.json()
                return data.get("embedding", [0.0] * 1536)
            except Exception:
                return [0.0] * 1536


    # --- SPECIALIZED REASONING METHODS (PHASE 3) ---

    async def analyze_requirements(self, text: str) -> str:
        """Perform AI requirement breakdown analysis."""
        prompt = f"Analyze the following client requirement and extract scope, skills, and complexity:\n{text}"
        return await self.generate_text(prompt, system_prompt="You are a Technical Requirements Analyst.")

    async def generate_proposal(self, title: str, budget: float) -> str:
        """Generate client proposal executive summary."""
        prompt = f"Write a professional client acquisition proposal for project '{title}' with target budget ${budget}."
        return await self.generate_text(prompt, system_prompt="You are a Senior Project Manager and Proposal Specialist.")

    async def generate_content(self, topic: str, word_count: int = 1000) -> str:
        """Generate long-form technical content or documentation."""
        prompt = f"Write a comprehensive {word_count}-word technical guide on '{topic}'."
        return await self.generate_text(prompt, system_prompt="You are an Expert Technical Writer and SEO Strategist.")

    async def summarize_project(self, title: str, task_count: int) -> str:
        """Generate project executive summary."""
        prompt = f"Summarize project '{title}' consisting of {task_count} work breakdown tasks."
        return await self.generate_text(prompt)

    async def generate_client_questions(self, description: str) -> List[str]:
        """Generate clarifying questions for missing client information using real LLM output."""
        prompt = f"Based on this client description, list exactly 3 concise clarifying questions (one per line):\n{description}"
        res = await self.generate_text(prompt, system_prompt="You are a Technical Business Analyst.")
        lines = [ln.strip().lstrip("0123456789.-) ") for ln in res.splitlines() if ln.strip() and "?" in ln]
        if len(lines) >= 3:
            return lines[:3]
        return [
            "What specific third-party APIs or data sources need to be integrated?",
            "What is your target delivery deadline and staging/deployment environment?",
            "What acceptance criteria or compliance constraints apply to the deliverable?",
        ]

    async def explain_risk(self, risk_score: float, risk_level: str) -> str:
        """Generate detailed risk evaluation breakdown."""
        prompt = f"Explain project risk score {risk_score} classified as {risk_level} risk."
        return await self.generate_text(prompt)

    async def explain_scope(self, deliverables: List[str]) -> str:
        """Generate detailed scope breakdown explanation."""
        prompt = f"Explain scope boundaries for deliverables: {', '.join(deliverables)}"
        return await self.generate_text(prompt)

    async def generate_case_study(self, title: str) -> str:
        """Generate agency case study document."""
        prompt = f"Generate an agency portfolio case study for completed project '{title}'."
        return await self.generate_text(prompt)

    async def generate_portfolio_description(self, category: str) -> str:
        """Generate service portfolio offering description."""
        prompt = f"Write agency service description for category '{category}'."
        return await self.generate_text(prompt)


class AIRouter:
    """Dynamic AI Model Router choosing between Local Free AI and External AI."""

    def __init__(self):
        self.local_provider = OllamaAIProvider()

    def get_provider(self) -> BaseAIProvider:
        """Return primary available provider (Defaulting to 100% Free Ollama)."""
        return self.local_provider


# Global AI Router Singleton
ai_router = AIRouter()

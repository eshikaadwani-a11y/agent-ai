"""LLM provider abstraction.

Supports OpenAI and Anthropic through LangChain, and a deterministic ``mock``
mode that requires no network access or API keys. The mock mode lets the entire
multi-agent pipeline run offline for demos, tests, and CI.
"""

from __future__ import annotations

import json
from typing import Any

from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings
from app.core.logging import get_logger

log = get_logger("llm")


class LLMClient:
    """Thin async wrapper over the configured chat model."""

    def __init__(self) -> None:
        self.provider = settings.effective_provider
        self._model: Any | None = None

    @property
    def is_mock(self) -> bool:
        return self.provider == "mock"

    def _build_model(self) -> Any:
        if self._model is not None:
            return self._model

        if self.provider == "openai":
            from langchain_openai import ChatOpenAI

            self._model = ChatOpenAI(
                model=settings.openai_model,
                api_key=settings.openai_api_key,
                temperature=0.3,
                timeout=120,
            )
        elif self.provider == "anthropic":
            from langchain_anthropic import ChatAnthropic

            self._model = ChatAnthropic(
                model=settings.anthropic_model,
                api_key=settings.anthropic_api_key,
                temperature=0.3,
                timeout=120,
            )
        else:  # pragma: no cover - mock has no model
            raise RuntimeError("No LLM model available in mock mode")

        return self._model

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        reraise=True,
    )
    async def complete(self, system: str, user: str) -> str:
        """Return a raw text completion."""
        if self.is_mock:  # pragma: no cover
            raise RuntimeError("complete() is unavailable in mock mode")

        from langchain_core.messages import HumanMessage, SystemMessage

        model = self._build_model()
        result = await model.ainvoke(
            [SystemMessage(content=system), HumanMessage(content=user)]
        )
        return str(result.content)

    async def complete_json(
        self, system: str, user: str, *, fallback: dict | None = None
    ) -> dict:
        """Return a parsed JSON object from the model.

        Appends a strict-JSON instruction and tolerantly extracts the first JSON
        object from the response. Falls back to ``fallback`` on parse errors.
        """
        if self.is_mock:  # pragma: no cover
            raise RuntimeError("complete_json() is unavailable in mock mode")

        system_json = (
            system
            + "\n\nRespond with a single valid JSON object only. "
            "Do not wrap it in markdown fences or prose."
        )
        text = await self.complete(system_json, user)
        try:
            return _extract_json(text)
        except Exception as exc:
            log.warning("json_parse_failed", error=str(exc))
            if fallback is not None:
                return fallback
            raise


def _extract_json(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:]
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("no JSON object found")
    return json.loads(text[start : end + 1])


_client: LLMClient | None = None


def get_llm() -> LLMClient:
    global _client
    if _client is None:
        _client = LLMClient()
    return _client

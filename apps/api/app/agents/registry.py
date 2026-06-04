"""Registry mapping each agent role to its ``run`` coroutine."""

from __future__ import annotations

from collections.abc import Awaitable, Callable

from app.agents.llm import LLMClient
from app.agents.roles import (
    architect,
    backend,
    designer,
    frontend,
    product_manager,
    qa,
)
from app.agents.schemas import AgentOutput
from app.models.types import AgentRole

Runner = Callable[[dict, LLMClient, dict], Awaitable[AgentOutput]]

RUNNERS: dict[AgentRole, Runner] = {
    AgentRole.product_manager: product_manager.run,
    AgentRole.architect: architect.run,
    AgentRole.designer: designer.run,
    AgentRole.backend: backend.run,
    AgentRole.frontend: frontend.run,
    AgentRole.qa: qa.run,
}

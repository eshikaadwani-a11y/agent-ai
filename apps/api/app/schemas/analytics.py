"""Analytics schemas."""

from __future__ import annotations

from pydantic import BaseModel

from app.models.types import AgentRole


class AgentPerformance(BaseModel):
    role: AgentRole
    success_rate: float
    avg_seconds: float
    runs: int


class AnalyticsSummary(BaseModel):
    projects_generated: int
    files_generated: int
    lines_of_code: int
    tokens_consumed: int
    bugs_fixed: int
    success_rate: float
    avg_generation_seconds: float
    agent_performance: list[AgentPerformance]
    projects_by_kind: dict[str, int]
    activity_last_14_days: list[dict[str, int | str]]

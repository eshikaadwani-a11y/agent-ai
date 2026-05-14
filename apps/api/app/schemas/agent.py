"""Agent-related response schemas."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.types import AgentRole, AgentStatus


class ArtifactOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    kind: str
    title: str
    content: str
    language: str | None = None
    created_at: datetime


class AgentLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    level: str
    message: str
    created_at: datetime


class AgentRunOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    role: AgentRole
    order_index: int
    status: AgentStatus
    progress: float
    started_at: datetime | None = None
    completed_at: datetime | None = None
    logs: list[AgentLogOut] = []
    artifacts: list[ArtifactOut] = []

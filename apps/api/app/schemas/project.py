"""Project request/response schemas."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.types import ProjectKind, ProjectStatus
from app.schemas.agent import AgentRunOut
from app.schemas.file import GeneratedFileOut


class ProjectCreate(BaseModel):
    prompt: str = Field(..., min_length=8, max_length=4000)
    name: str | None = Field(default=None, max_length=255)
    kind: ProjectKind = ProjectKind.saas
    auto_start: bool = True


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=255)
    prompt: str | None = Field(default=None, max_length=4000)
    kind: ProjectKind | None = None


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    prompt: str
    kind: ProjectKind
    status: ProjectStatus
    progress: float
    created_at: datetime
    updated_at: datetime


class ProjectActivityOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    kind: str
    actor: str
    message: str
    created_at: datetime


class ProjectDetail(ProjectOut):
    agents: list[AgentRunOut] = []
    files: list[GeneratedFileOut] = []
    activity: list[ProjectActivityOut] = []

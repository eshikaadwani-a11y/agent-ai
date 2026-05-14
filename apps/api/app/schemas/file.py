"""Generated file schemas."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.types import AgentRole


class GeneratedFileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    path: str
    content: str
    language: str
    agent: AgentRole
    bytes: int
    created_at: datetime

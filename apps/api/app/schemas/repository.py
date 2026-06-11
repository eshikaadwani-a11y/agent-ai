"""Repository understanding schemas."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RepositoryCreate(BaseModel):
    url: str = Field(..., max_length=512)
    default_branch: str = "main"


class SecurityIssue(BaseModel):
    severity: str  # low | medium | high | critical
    title: str
    file: str | None = None
    recommendation: str


class Improvement(BaseModel):
    area: str
    suggestion: str
    impact: str


class RepositoryAnalysis(BaseModel):
    summary: str
    languages: dict[str, int]
    architecture: str
    documentation: str
    improvements: list[Improvement]
    security_issues: list[SecurityIssue]


class RepositoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    url: str
    default_branch: str
    status: str
    file_count: int
    summary: str | None = None
    created_at: datetime

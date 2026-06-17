"""Deployment center schemas."""

from __future__ import annotations

from pydantic import BaseModel


class DeploymentArtifact(BaseModel):
    filename: str
    description: str
    content: str
    language: str = "yaml"


class EnvVar(BaseModel):
    key: str
    description: str
    required: bool = True
    example: str | None = None


class DeploymentPlan(BaseModel):
    summary: str
    frontend_target: str = "Vercel"
    backend_target: str = "Railway"
    steps: list[str]
    artifacts: list[DeploymentArtifact]
    env_vars: list[EnvVar]

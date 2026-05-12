"""Shared enums and column helpers used across models."""

from __future__ import annotations

import enum
import uuid
from datetime import UTC, datetime

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column


def utcnow() -> datetime:
    return datetime.now(UTC)


def gen_uuid() -> str:
    return str(uuid.uuid4())


class AgentRole(str, enum.Enum):
    product_manager = "product_manager"
    architect = "architect"
    designer = "designer"
    backend = "backend"
    frontend = "frontend"
    qa = "qa"


AGENT_ORDER: list[AgentRole] = [
    AgentRole.product_manager,
    AgentRole.architect,
    AgentRole.designer,
    AgentRole.backend,
    AgentRole.frontend,
    AgentRole.qa,
]


class AgentStatus(str, enum.Enum):
    pending = "pending"
    running = "running"
    completed = "completed"
    failed = "failed"
    skipped = "skipped"


class ProjectStatus(str, enum.Enum):
    draft = "draft"
    planning = "planning"
    generating = "generating"
    completed = "completed"
    failed = "failed"
    archived = "archived"


class ProjectKind(str, enum.Enum):
    saas = "saas"
    ecommerce = "ecommerce"
    social = "social"
    learning = "learning"
    ai_tool = "ai_tool"
    dashboard = "dashboard"
    crm = "crm"
    other = "other"


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )


class UUIDMixin:
    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=gen_uuid
    )

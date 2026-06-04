"""Agent run, logs, and produced artifacts."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.models.types import (
    AgentRole,
    AgentStatus,
    TimestampMixin,
    UUIDMixin,
)


class AgentRun(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "agent_runs"

    project_id: Mapped[str] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), index=True
    )
    role: Mapped[AgentRole] = mapped_column(Enum(AgentRole))
    order_index: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[AgentStatus] = mapped_column(
        Enum(AgentStatus), default=AgentStatus.pending
    )
    progress: Mapped[float] = mapped_column(Float, default=0.0)
    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    project = relationship("Project", back_populates="agents")
    logs = relationship(
        "AgentLog",
        back_populates="agent_run",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="AgentLog.created_at",
    )
    artifacts = relationship(
        "Artifact",
        back_populates="agent_run",
        cascade="all, delete-orphan",
        lazy="selectin",
    )


class AgentLog(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "agent_logs"

    agent_run_id: Mapped[str] = mapped_column(
        ForeignKey("agent_runs.id", ondelete="CASCADE"), index=True
    )
    level: Mapped[str] = mapped_column(String(16), default="info")
    message: Mapped[str] = mapped_column(Text)

    agent_run = relationship("AgentRun", back_populates="logs")


class Artifact(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "artifacts"

    agent_run_id: Mapped[str] = mapped_column(
        ForeignKey("agent_runs.id", ondelete="CASCADE"), index=True
    )
    kind: Mapped[str] = mapped_column(String(64))  # prd, architecture, wireframe, ...
    title: Mapped[str] = mapped_column(String(255))
    content: Mapped[str] = mapped_column(Text)
    language: Mapped[str | None] = mapped_column(String(32), nullable=True)

    agent_run = relationship("AgentRun", back_populates="artifacts")

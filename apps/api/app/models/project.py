"""Project aggregate root."""

from __future__ import annotations

from sqlalchemy import Enum, Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.models.types import (
    ProjectKind,
    ProjectStatus,
    TimestampMixin,
    UUIDMixin,
)


class Project(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "projects"

    name: Mapped[str] = mapped_column(String(255), index=True)
    prompt: Mapped[str] = mapped_column(Text)
    kind: Mapped[ProjectKind] = mapped_column(
        Enum(ProjectKind), default=ProjectKind.saas
    )
    status: Mapped[ProjectStatus] = mapped_column(
        Enum(ProjectStatus), default=ProjectStatus.draft, index=True
    )
    progress: Mapped[float] = mapped_column(Float, default=0.0)

    owner_id: Mapped[str | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    owner = relationship("User", back_populates="projects", lazy="selectin")

    agents = relationship(
        "AgentRun",
        back_populates="project",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="AgentRun.order_index",
    )
    files = relationship(
        "GeneratedFile",
        back_populates="project",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    activity = relationship(
        "ProjectActivity",
        back_populates="project",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="ProjectActivity.created_at.desc()",
    )

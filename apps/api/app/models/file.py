"""Generated source files belonging to a project."""

from __future__ import annotations

from sqlalchemy import Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.models.types import AgentRole, TimestampMixin, UUIDMixin


class GeneratedFile(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "generated_files"

    project_id: Mapped[str] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), index=True
    )
    path: Mapped[str] = mapped_column(String(512), index=True)
    content: Mapped[str] = mapped_column(Text)
    language: Mapped[str] = mapped_column(String(32), default="text")
    agent: Mapped[AgentRole] = mapped_column(Enum(AgentRole))
    bytes: Mapped[int] = mapped_column(Integer, default=0)

    project = relationship("Project", back_populates="files")

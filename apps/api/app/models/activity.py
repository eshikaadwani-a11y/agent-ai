"""Project activity timeline entries."""

from __future__ import annotations

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.models.types import TimestampMixin, UUIDMixin


class ProjectActivity(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "project_activity"

    project_id: Mapped[str] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), index=True
    )
    # created | updated | deleted | agent_started | agent_completed | generation_completed
    kind: Mapped[str] = mapped_column(String(48), index=True)
    actor: Mapped[str] = mapped_column(String(64), default="system")
    message: Mapped[str] = mapped_column(Text)

    project = relationship("Project", back_populates="activity")

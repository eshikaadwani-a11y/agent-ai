"""Uploaded/linked GitHub repositories for codebase understanding."""

from __future__ import annotations

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base
from app.models.types import TimestampMixin, UUIDMixin


class Repository(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "repositories"

    owner_id: Mapped[str | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    name: Mapped[str] = mapped_column(String(255))
    url: Mapped[str] = mapped_column(String(512))
    default_branch: Mapped[str] = mapped_column(String(128), default="main")
    # pending | analyzing | analyzed | failed
    status: Mapped[str] = mapped_column(String(32), default="pending", index=True)
    file_count: Mapped[int] = mapped_column(Integer, default=0)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    analysis: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON string

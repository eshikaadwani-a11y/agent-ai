"""Vector-backed memory records for the RAG system.

Uses pgvector when available; the column gracefully degrades to JSON-encoded
floats so the model still imports on databases without the extension.
"""

from __future__ import annotations

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.config import settings
from app.db.session import Base
from app.models.types import TimestampMixin, UUIDMixin

EMBEDDING_DIM = 1536

try:  # pragma: no cover - depends on optional extension
    from pgvector.sqlalchemy import Vector

    _EmbeddingType = Vector(EMBEDDING_DIM)
except Exception:  # pragma: no cover
    from sqlalchemy import JSON

    _EmbeddingType = JSON


class MemoryRecord(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "memory_records"

    owner_id: Mapped[str | None] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True
    )
    project_id: Mapped[str | None] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), nullable=True, index=True
    )
    # conversation | project | preference | tech_choice
    scope: Mapped[str] = mapped_column(String(32), default="conversation", index=True)
    content: Mapped[str] = mapped_column(Text)
    embedding = mapped_column(_EmbeddingType, nullable=True)

    @staticmethod
    def embedding_dim() -> int:
        return EMBEDDING_DIM

    @staticmethod
    def using_pgvector() -> bool:
        return settings.effective_provider != "mock"

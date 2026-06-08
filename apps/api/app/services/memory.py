"""AI Memory System (RAG) — service layer.

Stores conversations, project context, decisions, and preferences as
embeddings, and retrieves the most relevant memories for a query.

Backends, in order of preference:
1. **ChromaDB** (vector database) — used when reachable.
2. **PostgreSQL/pgvector** — durable relational fallback.

Embeddings use the configured provider, with a deterministic hash-based
pseudo-embedding fallback so similarity search works fully offline.
"""

from __future__ import annotations

import hashlib
import math
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.logging import get_logger
from app.models import MemoryRecord
from app.models.memory import EMBEDDING_DIM
from app.services.vector_memory import get_chroma

log = get_logger("memory")


def _hash_embedding(text: str, dim: int = EMBEDDING_DIM) -> list[float]:
    """Deterministic pseudo-embedding for offline mode."""
    vec = [0.0] * dim
    for tok in text.lower().split():
        h = int(hashlib.sha256(tok.encode()).hexdigest(), 16)
        vec[h % dim] += 1.0
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


async def embed(text: str) -> list[float]:
    if settings.effective_provider == "openai":
        try:  # pragma: no cover - network
            from openai import AsyncOpenAI

            client = AsyncOpenAI(api_key=settings.openai_api_key)
            resp = await client.embeddings.create(
                model=settings.embedding_model, input=text[:8000]
            )
            return resp.data[0].embedding
        except Exception as exc:
            log.warning("embed_failed_fallback", error=str(exc))
    return _hash_embedding(text)


def _cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a)) or 1.0
    nb = math.sqrt(sum(y * y for y in b)) or 1.0
    return dot / (na * nb)


async def remember(
    session: AsyncSession,
    content: str,
    *,
    scope: str = "conversation",
    owner_id: str | None = None,
    project_id: str | None = None,
) -> dict[str, Any]:
    vector = await embed(content)
    chroma = get_chroma()

    if chroma.available():
        record_id = await chroma.add(
            content,
            vector,
            {"scope": scope, "owner_id": owner_id, "project_id": project_id},
        )
        return {"id": record_id, "content": content, "scope": scope}

    record = MemoryRecord(
        owner_id=owner_id,
        project_id=project_id,
        scope=scope,
        content=content,
        embedding=vector,
    )
    session.add(record)
    await session.commit()
    await session.refresh(record)
    return {"id": record.id, "content": record.content, "scope": record.scope}


async def recall(
    session: AsyncSession,
    query: str,
    *,
    owner_id: str | None = None,
    top_k: int = 5,
) -> list[dict[str, Any]]:
    """Return the top-k most relevant memories with similarity scores."""
    query_vec = await embed(query)
    chroma = get_chroma()

    if chroma.available():
        where = {"owner_id": owner_id} if owner_id else None
        return await chroma.query(query_vec, top_k=top_k, where=where)

    stmt = select(MemoryRecord)
    if owner_id:
        stmt = stmt.where(MemoryRecord.owner_id == owner_id)
    result = await session.execute(stmt.limit(500))

    scored: list[dict[str, Any]] = []
    for rec in result.scalars().all():
        if rec.embedding is None:
            continue
        try:
            score = _cosine(query_vec, list(rec.embedding))
        except Exception:
            continue
        scored.append(
            {"id": rec.id, "content": rec.content, "scope": rec.scope, "score": round(score, 4)}
        )

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_k]


async def build_context(
    session: AsyncSession, query: str, *, owner_id: str | None = None
) -> str:
    """Assemble a memory context block to prime agents with."""
    hits = await recall(session, query, owner_id=owner_id, top_k=5)
    if not hits:
        return ""
    lines = [f"- ({h['scope']}, {h.get('score', 0):.2f}) {h['content']}" for h in hits]
    return "Relevant memory:\n" + "\n".join(lines)

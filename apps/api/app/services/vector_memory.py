"""ChromaDB-backed long-term memory store.

Provides the vector layer for the AI Memory System (RAG). Agents store
conversations, project context, decisions, and preferences here, then retrieve
the most relevant memories for a new request via vector search.

Connection strategy:
- If ``CHROMA_HOST`` is set, connect to a Chroma server (e.g. the docker
  service) over HTTP.
- Otherwise use a local persistent client at ``CHROMA_PATH`` — no server needed.

Embeddings reuse the provider-aware ``embed`` helper, which falls back to a
deterministic local embedding when no API key is configured, so memory works
fully offline.
"""

from __future__ import annotations

import uuid
from typing import Any

from app.core.config import settings
from app.core.logging import get_logger

log = get_logger("vector_memory")


class ChromaMemory:
    """Thin async-friendly wrapper around a ChromaDB collection."""

    def __init__(self) -> None:
        self._collection: Any | None = None
        self._available: bool | None = None

    def available(self) -> bool:
        if self._available is None:
            try:
                self._collection = self._build_collection()
                self._available = True
            except Exception as exc:  # pragma: no cover - optional dependency
                log.warning("chroma_unavailable", error=str(exc))
                self._available = False
        return self._available

    def _build_collection(self) -> Any:
        import chromadb

        if settings.chroma_host:
            client = chromadb.HttpClient(
                host=settings.chroma_host, port=settings.chroma_port
            )
        else:
            client = chromadb.PersistentClient(path=settings.chroma_path)

        return client.get_or_create_collection(
            name=settings.chroma_collection,
            metadata={"hnsw:space": "cosine"},
        )

    async def add(
        self, content: str, embedding: list[float], metadata: dict[str, Any]
    ) -> str:
        record_id = str(uuid.uuid4())
        clean_meta = {k: v for k, v in metadata.items() if v is not None}
        self._collection.add(  # type: ignore[union-attr]
            ids=[record_id],
            documents=[content],
            embeddings=[embedding],
            metadatas=[clean_meta or {"scope": "conversation"}],
        )
        return record_id

    async def query(
        self, embedding: list[float], top_k: int = 5, where: dict | None = None
    ) -> list[dict[str, Any]]:
        result = self._collection.query(  # type: ignore[union-attr]
            query_embeddings=[embedding],
            n_results=top_k,
            where=where or None,
        )
        ids = result.get("ids", [[]])[0]
        docs = result.get("documents", [[]])[0]
        metas = result.get("metadatas", [[]])[0]
        dists = result.get("distances", [[]])[0]
        hits: list[dict[str, Any]] = []
        for i, doc in enumerate(docs):
            # cosine distance -> similarity score
            score = 1.0 - float(dists[i]) if i < len(dists) else 0.0
            hits.append(
                {
                    "id": ids[i] if i < len(ids) else str(i),
                    "content": doc,
                    "scope": (metas[i] or {}).get("scope", "conversation") if i < len(metas) else "conversation",
                    "score": round(score, 4),
                }
            )
        return hits


_store: ChromaMemory | None = None


def get_chroma() -> ChromaMemory:
    global _store
    if _store is None:
        _store = ChromaMemory()
    return _store

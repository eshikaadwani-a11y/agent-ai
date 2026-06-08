"""AI Memory System (RAG) endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import db_session
from app.services import memory as memory_service

router = APIRouter(prefix="/memory", tags=["memory"])


class RememberRequest(BaseModel):
    content: str
    scope: str = "conversation"  # conversation | project | preference | tech_choice
    owner_id: str | None = None
    project_id: str | None = None


class MemoryHit(BaseModel):
    id: str
    content: str
    scope: str
    score: float


class RecallRequest(BaseModel):
    query: str
    owner_id: str | None = None
    top_k: int = 5


@router.post("/remember", response_model=MemoryHit)
async def remember(
    payload: RememberRequest, db: AsyncSession = Depends(db_session)
) -> MemoryHit:
    record = await memory_service.remember(
        db,
        payload.content,
        scope=payload.scope,
        owner_id=payload.owner_id,
        project_id=payload.project_id,
    )
    return MemoryHit(
        id=record["id"], content=record["content"], scope=record["scope"], score=1.0
    )


@router.post("/recall", response_model=list[MemoryHit])
async def recall(
    payload: RecallRequest, db: AsyncSession = Depends(db_session)
) -> list[MemoryHit]:
    hits = await memory_service.recall(
        db, payload.query, owner_id=payload.owner_id, top_k=payload.top_k
    )
    return [
        MemoryHit(
            id=h["id"],
            content=h["content"],
            scope=h["scope"],
            score=round(h.get("score", 0.0), 4),
        )
        for h in hits
    ]

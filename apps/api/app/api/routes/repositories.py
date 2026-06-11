"""Repository Understanding endpoints."""

from __future__ import annotations

import json

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import db_session
from app.models import Repository
from app.schemas.repository import (
    RepositoryAnalysis,
    RepositoryCreate,
    RepositoryOut,
)
from app.services import repo_analysis

router = APIRouter(prefix="/repositories", tags=["repositories"])


@router.get("", response_model=list[RepositoryOut])
async def list_repositories(db: AsyncSession = Depends(db_session)) -> list[Repository]:
    result = await db.execute(select(Repository).order_by(Repository.created_at.desc()))
    return list(result.scalars().all())


@router.post("", response_model=RepositoryOut, status_code=status.HTTP_201_CREATED)
async def add_repository(
    payload: RepositoryCreate, db: AsyncSession = Depends(db_session)
) -> Repository:
    name = payload.url.rstrip("/").split("/")[-1] or "repository"
    repo = Repository(
        name=name,
        url=payload.url,
        default_branch=payload.default_branch,
        status="pending",
    )
    db.add(repo)
    await db.commit()
    await db.refresh(repo)
    return repo


@router.post("/{repo_id}/analyze", response_model=RepositoryAnalysis)
async def analyze_repository(
    repo_id: str, db: AsyncSession = Depends(db_session)
) -> RepositoryAnalysis:
    repo = await db.get(Repository, repo_id)
    if repo is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Repository not found")

    repo.status = "analyzing"
    await db.commit()

    analysis = await repo_analysis.analyze(repo.url)

    repo.status = "analyzed"
    repo.summary = analysis.summary
    repo.analysis = json.dumps(analysis.model_dump())
    repo.file_count = sum(analysis.languages.values())
    await db.commit()
    return analysis

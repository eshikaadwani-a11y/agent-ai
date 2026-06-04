"""Agent timeline + generated files endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import db_session
from app.models import AgentRun, GeneratedFile, Project
from app.schemas.agent import AgentRunOut
from app.schemas.file import GeneratedFileOut

router = APIRouter(tags=["agents"])


@router.get("/projects/{project_id}/agents", response_model=list[AgentRunOut])
async def get_timeline(
    project_id: str, db: AsyncSession = Depends(db_session)
) -> list[AgentRun]:
    result = await db.execute(
        select(AgentRun)
        .where(AgentRun.project_id == project_id)
        .order_by(AgentRun.order_index)
    )
    runs = list(result.scalars().all())
    if not runs and await db.get(Project, project_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found")
    return runs


@router.get("/projects/{project_id}/files", response_model=list[GeneratedFileOut])
async def list_files(
    project_id: str, db: AsyncSession = Depends(db_session)
) -> list[GeneratedFile]:
    result = await db.execute(
        select(GeneratedFile)
        .where(GeneratedFile.project_id == project_id)
        .order_by(GeneratedFile.path)
    )
    return list(result.scalars().all())


@router.get("/files/{file_id}", response_model=GeneratedFileOut)
async def get_file(
    file_id: str, db: AsyncSession = Depends(db_session)
) -> GeneratedFile:
    file = await db.get(GeneratedFile, file_id)
    if file is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "File not found")
    return file

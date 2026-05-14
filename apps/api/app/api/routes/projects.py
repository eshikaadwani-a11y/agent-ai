"""Project workspace endpoints: create, edit, delete, history & activity."""

from __future__ import annotations

import re

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import db_session
from app.models import Project, ProjectActivity
from app.models.types import ProjectStatus
from app.schemas.project import (
    ProjectActivityOut,
    ProjectCreate,
    ProjectDetail,
    ProjectOut,
    ProjectUpdate,
)

router = APIRouter(prefix="/projects", tags=["projects"])


def _name_from_prompt(prompt: str) -> str:
    words = [w for w in re.sub(r"[^a-zA-Z0-9 ]", " ", prompt).split() if len(w) > 2]
    return " ".join(w.capitalize() for w in words[:3]) or "Untitled Project"


async def _log_activity(
    db: AsyncSession, project_id: str, kind: str, message: str, actor: str = "user"
) -> None:
    db.add(
        ProjectActivity(project_id=project_id, kind=kind, message=message, actor=actor)
    )


@router.get("", response_model=list[ProjectOut])
async def list_projects(db: AsyncSession = Depends(db_session)) -> list[Project]:
    result = await db.execute(select(Project).order_by(Project.created_at.desc()))
    return list(result.scalars().all())


@router.post("", response_model=ProjectDetail, status_code=status.HTTP_201_CREATED)
async def create_project(
    payload: ProjectCreate, db: AsyncSession = Depends(db_session)
) -> Project:
    project = Project(
        name=payload.name or _name_from_prompt(payload.prompt),
        prompt=payload.prompt,
        kind=payload.kind,
        status=ProjectStatus.draft,
        progress=0.0,
    )
    db.add(project)
    await db.flush()
    await _log_activity(db, project.id, "created", f"Project '{project.name}' created")
    await db.commit()
    await db.refresh(project)
    return project


@router.get("/{project_id}", response_model=ProjectDetail)
async def get_project(
    project_id: str, db: AsyncSession = Depends(db_session)
) -> Project:
    project = await db.get(Project, project_id)
    if project is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found")
    return project


@router.get("/{project_id}/activity", response_model=list[ProjectActivityOut])
async def project_activity(
    project_id: str, db: AsyncSession = Depends(db_session)
) -> list[ProjectActivity]:
    result = await db.execute(
        select(ProjectActivity)
        .where(ProjectActivity.project_id == project_id)
        .order_by(ProjectActivity.created_at.desc())
    )
    return list(result.scalars().all())


@router.patch("/{project_id}", response_model=ProjectOut)
async def update_project(
    project_id: str, payload: ProjectUpdate, db: AsyncSession = Depends(db_session)
) -> Project:
    project = await db.get(Project, project_id)
    if project is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found")
    if payload.name is not None:
        project.name = payload.name
    if payload.prompt is not None:
        project.prompt = payload.prompt
    if payload.kind is not None:
        project.kind = payload.kind
    await _log_activity(db, project.id, "updated", "Project details updated")
    await db.commit()
    await db.refresh(project)
    return project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    project_id: str, db: AsyncSession = Depends(db_session)
) -> None:
    project = await db.get(Project, project_id)
    if project is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Project not found")
    await db.delete(project)
    await db.commit()

"""Deployment Center endpoint."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import db_session
from app.models import Project
from app.schemas.deployment import DeploymentPlan
from app.services.deployment import generate_plan

router = APIRouter(prefix="/deployment", tags=["deployment"])


@router.get("/plan", response_model=DeploymentPlan)
async def deployment_plan() -> DeploymentPlan:
    return generate_plan()


@router.get("/plan/{project_id}", response_model=DeploymentPlan)
async def project_deployment_plan(
    project_id: str, db: AsyncSession = Depends(db_session)
) -> DeploymentPlan:
    project = await db.get(Project, project_id)
    name = project.name if project else "your project"
    return generate_plan(name)

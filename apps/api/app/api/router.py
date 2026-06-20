"""Aggregate API router mounted under the versioned prefix."""

from __future__ import annotations

from fastapi import APIRouter

from app.api.routes import (
    agents,
    analytics,
    auth,
    deployment,
    memory,
    projects,
    refactor,
    repositories,
    ws,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(projects.router)
api_router.include_router(agents.router)
api_router.include_router(memory.router)
api_router.include_router(repositories.router)
api_router.include_router(refactor.router)
api_router.include_router(deployment.router)
api_router.include_router(analytics.router)
api_router.include_router(ws.router)

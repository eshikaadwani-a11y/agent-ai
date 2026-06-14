"""Autonomous Refactoring endpoint."""

from __future__ import annotations

from fastapi import APIRouter

from app.services.refactor import RefactorRequest, RefactorResult, refactor

router = APIRouter(prefix="/refactor", tags=["refactor"])


@router.post("", response_model=RefactorResult)
async def autonomous_refactor(payload: RefactorRequest) -> RefactorResult:
    return await refactor(payload)

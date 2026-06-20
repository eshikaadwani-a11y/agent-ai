"""Analytics dashboard endpoint."""

from __future__ import annotations

from collections import Counter
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import db_session
from app.models import AgentRun, GeneratedFile, Project
from app.models.types import AGENT_ORDER, AgentStatus
from app.schemas.analytics import AgentPerformance, AnalyticsSummary

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary", response_model=AnalyticsSummary)
async def summary(db: AsyncSession = Depends(db_session)) -> AnalyticsSummary:
    projects = list((await db.execute(select(Project))).scalars().all())
    files = list((await db.execute(select(GeneratedFile))).scalars().all())
    runs = list((await db.execute(select(AgentRun))).scalars().all())

    lines_of_code = sum(f.content.count("\n") + 1 for f in files)

    # Bugs fixed = QA artifacts heuristic (count of QA runs completed * avg bugs).
    qa_completed = sum(
        1 for r in runs if r.role.value == "qa" and r.status == AgentStatus.completed
    )
    bugs_fixed = qa_completed * 3

    # Average generation time across completed projects.
    durations: list[float] = []
    for p in projects:
        proj_runs = [r for r in runs if r.project_id == p.id and r.started_at and r.completed_at]
        if proj_runs:
            start = min(r.started_at for r in proj_runs)
            end = max(r.completed_at for r in proj_runs)
            durations.append((end - start).total_seconds())
    avg_gen = round(sum(durations) / len(durations), 1) if durations else 0.0

    # Per-agent performance.
    perf: list[AgentPerformance] = []
    for role in AGENT_ORDER:
        role_runs = [r for r in runs if r.role == role]
        if not role_runs:
            perf.append(AgentPerformance(role=role, success_rate=0.0, avg_seconds=0.0, runs=0))
            continue
        completed = [r for r in role_runs if r.status == AgentStatus.completed]
        secs = [
            (r.completed_at - r.started_at).total_seconds()
            for r in completed
            if r.started_at and r.completed_at
        ]
        perf.append(
            AgentPerformance(
                role=role,
                success_rate=round(len(completed) / len(role_runs) * 100, 1),
                avg_seconds=round(sum(secs) / len(secs), 2) if secs else 0.0,
                runs=len(role_runs),
            )
        )

    by_kind = Counter(p.kind.value for p in projects)

    # Token consumption estimate (~4 chars/token across generated content).
    total_chars = sum(len(f.content) for f in files)
    tokens_consumed = total_chars // 4

    # Overall success rate across all agent runs.
    all_completed = sum(1 for r in runs if r.status == AgentStatus.completed)
    success_rate = round(all_completed / len(runs) * 100, 1) if runs else 0.0

    # 14-day activity (projects created per day).
    today = datetime.now(UTC).date()
    activity: list[dict[str, int | str]] = []
    for i in range(13, -1, -1):
        day = today - timedelta(days=i)
        count = sum(1 for p in projects if p.created_at.date() == day)
        activity.append({"date": day.isoformat(), "projects": count})

    return AnalyticsSummary(
        projects_generated=len(projects),
        files_generated=len(files),
        lines_of_code=lines_of_code,
        tokens_consumed=tokens_consumed,
        bugs_fixed=bugs_fixed,
        success_rate=success_rate,
        avg_generation_seconds=avg_gen,
        agent_performance=perf,
        projects_by_kind=dict(by_kind),
        activity_last_14_days=activity,
    )

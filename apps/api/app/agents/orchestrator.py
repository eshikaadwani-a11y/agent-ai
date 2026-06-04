"""Orchestrates the multi-agent pipeline for a project.

Responsibilities:
- Run agents in order (via LangGraph, with a sequential fallback).
- Persist agent runs, logs, artifacts, and generated files.
- Stream realtime events to subscribers as work happens.
- Update project + agent progress/status throughout.
"""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime

from sqlalchemy import select

from app.agents import context, registry
from app.agents.llm import get_llm
from app.agents.schemas import AgentOutput
from app.core.logging import get_logger
from app.db.session import AsyncSessionLocal
from app.models import AgentLog, AgentRun, Artifact, GeneratedFile, Project, ProjectActivity
from app.models.types import (
    AGENT_ORDER,
    AgentRole,
    AgentStatus,
    ProjectStatus,
)
from app.realtime import event_bus

log = get_logger("orchestrator")


def _utcnow() -> datetime:
    return datetime.now(UTC)


class Orchestrator:
    def __init__(self, project_id: str) -> None:
        self.project_id = project_id
        self.llm = get_llm()

    async def run(self) -> None:
        """Entry point — typically launched as a background task."""
        try:
            await self._run_pipeline()
        except Exception as exc:  # pragma: no cover - defensive
            log.error("pipeline_failed", project_id=self.project_id, error=str(exc))
            await self._set_project_status(ProjectStatus.failed, None)

    async def _run_pipeline(self) -> None:
        async with AsyncSessionLocal() as session:
            project = await session.get(Project, self.project_id)
            if project is None:
                log.warning("project_missing", project_id=self.project_id)
                return
            ctx = context.derive_context(project.prompt, project.kind.value)
            # Prime agents with relevant long-term memory (RAG).
            try:
                from app.services import memory as memory_service

                memory_context = await memory_service.build_context(
                    session, project.prompt, owner_id=project.owner_id
                )
            except Exception as exc:
                log.warning("memory_recall_skipped", error=str(exc))
                memory_context = ""
            state: dict = {
                "project_id": self.project_id,
                "prompt": project.prompt,
                "kind": project.kind.value,
                "memory_context": memory_context,
                "files": [],
            }
            project_prompt = project.prompt
            project_name = project.name
            owner_id = project.owner_id

        await self._set_project_status(ProjectStatus.generating, 0.0)

        # Drive the pipeline through the LangGraph state machine when available,
        # falling back to an equivalent sequential runner otherwise.
        try:
            await self._run_with_langgraph(state, ctx)
        except Exception as exc:
            log.warning("langgraph_fallback", error=str(exc))
            await self._run_sequential(state, ctx)

        await self._set_project_status(ProjectStatus.completed, 100.0)
        await self._log_activity(
            "generation_completed", "All agents finished — project generated"
        )
        # Persist this project to long-term memory for future recall.
        try:
            from app.services import memory as memory_service

            async with AsyncSessionLocal() as session:
                await memory_service.remember(
                    session,
                    f"Built '{project_name}' from prompt: {project_prompt}",
                    scope="project",
                    owner_id=owner_id,
                    project_id=self.project_id,
                )
        except Exception as exc:
            log.warning("memory_write_skipped", error=str(exc))
        await event_bus.publish(
            self.project_id,
            {"type": "project.completed", "projectId": self.project_id},
        )

    async def _run_with_langgraph(self, state: dict, ctx: dict) -> None:
        from app.agents.graph import build_graph

        nodes = {role: self._make_node(role, ctx) for role in AGENT_ORDER}
        compiled = build_graph(nodes)
        await compiled.ainvoke(state)

    def _make_node(self, role: AgentRole, ctx: dict):
        total = len(AGENT_ORDER)

        async def node(state: dict) -> dict:
            output = await self._execute_agent(role, state, ctx)
            index = AGENT_ORDER.index(role)
            await self._set_project_status(
                ProjectStatus.generating, round((index + 1) / total * 100, 1)
            )
            return {**output.data, "files": output.files}

        return node

    async def _run_sequential(self, state: dict, ctx: dict) -> None:
        total = len(AGENT_ORDER)
        for index, role in enumerate(AGENT_ORDER):
            output = await self._execute_agent(role, state, ctx)
            self._merge_state(state, role, output)
            await self._set_project_status(
                ProjectStatus.generating, round((index + 1) / total * 100, 1)
            )

    async def _execute_agent(self, role: AgentRole, state: dict, ctx: dict) -> AgentOutput:
        run_id = await self._begin_run(role)
        await self._emit_agent_status(role, AgentStatus.running, 0.0)

        runner = registry.RUNNERS[role]
        try:
            # Light progress heartbeat so the UI animates during the call.
            output = await runner(state, self.llm, ctx)
        except Exception as exc:
            await self._log(run_id, role, "error", f"Agent failed: {exc}")
            await self._finish_run(run_id, AgentStatus.failed)
            await self._emit_agent_status(role, AgentStatus.failed, 100.0)
            raise

        # Stream logs with a small delay for a natural "working" feel.
        steps = max(len(output.logs), 1)
        for i, line in enumerate(output.logs):
            await self._log(run_id, role, "info", line)
            await self._emit_log(role, "info", line)
            await self._emit_agent_status(role, AgentStatus.running, round((i + 1) / steps * 90, 1))
            await asyncio.sleep(0.15)

        await self._persist_artifacts(run_id, role, output)
        await self._persist_files(role, output)
        await self._finish_run(run_id, AgentStatus.completed)
        await self._log_activity(
            "agent_completed", f"{role.value} agent completed", actor=role.value
        )
        await self._emit_agent_status(role, AgentStatus.completed, 100.0)
        return output

    async def _log_activity(self, kind: str, message: str, actor: str = "system") -> None:
        async with AsyncSessionLocal() as session:
            session.add(
                ProjectActivity(
                    project_id=self.project_id, kind=kind, message=message, actor=actor
                )
            )
            await session.commit()

    # --------------------------------------------------------------------- #
    # State merge
    # --------------------------------------------------------------------- #
    def _merge_state(self, state: dict, role: AgentRole, output: AgentOutput) -> None:
        state.setdefault("files", [])
        state["files"].extend(output.files)
        for key, value in output.data.items():
            state[key] = value

    # --------------------------------------------------------------------- #
    # Persistence helpers
    # --------------------------------------------------------------------- #
    async def _begin_run(self, role: AgentRole) -> str:
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(AgentRun).where(
                    AgentRun.project_id == self.project_id, AgentRun.role == role
                )
            )
            run = result.scalar_one_or_none()
            if run is None:
                run = AgentRun(
                    project_id=self.project_id,
                    role=role,
                    order_index=AGENT_ORDER.index(role),
                )
                session.add(run)
            run.status = AgentStatus.running
            run.started_at = _utcnow()
            run.progress = 0.0
            await session.commit()
            return run.id

    async def _finish_run(self, run_id: str, status: AgentStatus) -> None:
        async with AsyncSessionLocal() as session:
            run = await session.get(AgentRun, run_id)
            if run:
                run.status = status
                run.progress = 100.0 if status == AgentStatus.completed else run.progress
                run.completed_at = _utcnow()
                await session.commit()

    async def _log(self, run_id: str, role: AgentRole, level: str, message: str) -> None:
        async with AsyncSessionLocal() as session:
            session.add(AgentLog(agent_run_id=run_id, level=level, message=message))
            await session.commit()

    async def _persist_artifacts(self, run_id: str, role: AgentRole, output: AgentOutput) -> None:
        async with AsyncSessionLocal() as session:
            for art in output.artifacts:
                session.add(
                    Artifact(
                        agent_run_id=run_id,
                        kind=art.kind,
                        title=art.title,
                        content=art.content,
                        language=art.language,
                    )
                )
            await session.commit()
        for art in output.artifacts:
            await event_bus.publish(
                self.project_id,
                {
                    "type": "agent.artifact",
                    "projectId": self.project_id,
                    "role": role.value,
                    "artifact": {"kind": art.kind, "title": art.title, "language": art.language},
                },
            )

    async def _persist_files(self, role: AgentRole, output: AgentOutput) -> None:
        async with AsyncSessionLocal() as session:
            for f in output.files:
                session.add(
                    GeneratedFile(
                        project_id=self.project_id,
                        path=f.path,
                        content=f.content,
                        language=f.language,
                        agent=role,
                        bytes=f.bytes,
                    )
                )
            await session.commit()
        for f in output.files:
            await event_bus.publish(
                self.project_id,
                {
                    "type": "file.created",
                    "projectId": self.project_id,
                    "file": {"path": f.path, "language": f.language, "bytes": f.bytes},
                },
            )

    async def _set_project_status(self, status: ProjectStatus, progress: float | None) -> None:
        async with AsyncSessionLocal() as session:
            project = await session.get(Project, self.project_id)
            if project:
                project.status = status
                if progress is not None:
                    project.progress = progress
                await session.commit()
        await event_bus.publish(
            self.project_id,
            {
                "type": "project.status",
                "projectId": self.project_id,
                "status": status.value,
                "progress": progress,
            },
        )

    # --------------------------------------------------------------------- #
    # Event emit helpers
    # --------------------------------------------------------------------- #
    async def _emit_agent_status(self, role: AgentRole, status: AgentStatus, progress: float) -> None:
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(AgentRun).where(
                    AgentRun.project_id == self.project_id, AgentRun.role == role
                )
            )
            run = result.scalar_one_or_none()
            if run:
                run.progress = progress
                await session.commit()
        await event_bus.publish(
            self.project_id,
            {
                "type": "agent.status",
                "projectId": self.project_id,
                "role": role.value,
                "status": status.value,
                "progress": progress,
            },
        )

    async def _emit_log(self, role: AgentRole, level: str, message: str) -> None:
        await event_bus.publish(
            self.project_id,
            {
                "type": "agent.log",
                "projectId": self.project_id,
                "role": role.value,
                "log": {"ts": _utcnow().isoformat(), "level": level, "message": message},
            },
        )


async def launch_pipeline(project_id: str) -> None:
    """Fire-and-forget launcher used by the API layer."""
    orchestrator = Orchestrator(project_id)
    await orchestrator.run()

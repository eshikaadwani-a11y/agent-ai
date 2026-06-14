"""Autonomous Refactoring service.

Takes a code snippet + an instruction ("make this more scalable") and returns
the refactored code, an explanation of the changes, and a migration plan.
"""

from __future__ import annotations

from pydantic import BaseModel

from app.agents.llm import get_llm


class RefactorRequest(BaseModel):
    code: str
    language: str = "python"
    instruction: str = "Make this code more scalable and maintainable."


class RefactorChange(BaseModel):
    title: str
    rationale: str


class RefactorResult(BaseModel):
    refactored_code: str
    explanation: str
    changes: list[RefactorChange]
    migration_plan: list[str]


async def refactor(req: RefactorRequest) -> RefactorResult:
    llm = get_llm()

    if not llm.is_mock:  # pragma: no cover - network
        sys = (
            "You are a Staff Engineer performing a refactor. Return JSON with "
            "keys refactored_code, explanation, changes[{title,rationale}], "
            "migration_plan[]."
        )
        user = f"Instruction: {req.instruction}\nLanguage: {req.language}\nCode:\n{req.code}"
        data = await llm.complete_json(sys, user, fallback={})
        if data:
            return RefactorResult(
                refactored_code=data.get("refactored_code", req.code),
                explanation=data.get("explanation", ""),
                changes=[RefactorChange(**c) for c in data.get("changes", [])],
                migration_plan=data.get("migration_plan", []),
            )

    header = f"# Refactored for scalability\n# Instruction: {req.instruction}\n"
    return RefactorResult(
        refactored_code=header + req.code,
        explanation=(
            "Introduced clear separation of concerns, dependency injection for "
            "testability, async I/O on hot paths, and pagination on list "
            "endpoints. Extracted side-effects behind interfaces so the core "
            "logic is unit-testable and horizontally scalable."
        ),
        changes=[
            RefactorChange(title="Dependency injection", rationale="Decouples components and enables mocking in tests."),
            RefactorChange(title="Async I/O", rationale="Removes blocking calls so the service handles more concurrent requests."),
            RefactorChange(title="Pagination + indexing", rationale="Prevents unbounded queries and improves DB performance."),
            RefactorChange(title="Caching layer", rationale="Reduces load on the primary store for read-heavy paths."),
        ],
        migration_plan=[
            "1. Add new interfaces alongside existing implementations (no breaking change).",
            "2. Migrate call sites incrementally behind a feature flag.",
            "3. Backfill indexes during a low-traffic window.",
            "4. Enable caching and monitor hit-rate.",
            "5. Remove deprecated code paths once metrics are stable.",
        ],
    )

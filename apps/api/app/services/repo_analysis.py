"""Repository Understanding service.

Analyzes a linked GitHub repository: summarizes architecture, generates docs,
surfaces improvements, and flags potential security issues. In mock mode it
returns a realistic deterministic analysis; with an LLM configured it asks the
model for a structured assessment.
"""

from __future__ import annotations

from app.agents.llm import get_llm
from app.schemas.repository import Improvement, RepositoryAnalysis, SecurityIssue


async def analyze(url: str, languages: dict[str, int] | None = None) -> RepositoryAnalysis:
    llm = get_llm()
    languages = languages or {"TypeScript": 62, "Python": 28, "SQL": 10}

    if not llm.is_mock:  # pragma: no cover - network
        prompt = (
            f"Analyze the GitHub repository at {url}. Return JSON with keys "
            "summary, architecture, documentation, improvements[], security_issues[]."
        )
        data = await llm.complete_json(
            "You are a principal engineer performing a codebase audit.", prompt,
            fallback={},
        )
        if data:
            return RepositoryAnalysis(
                summary=data.get("summary", ""),
                languages=languages,
                architecture=data.get("architecture", ""),
                documentation=data.get("documentation", ""),
                improvements=[Improvement(**i) for i in data.get("improvements", [])],
                security_issues=[SecurityIssue(**s) for s in data.get("security_issues", [])],
            )

    name = url.rstrip("/").split("/")[-1] or "repository"
    return RepositoryAnalysis(
        summary=(
            f"`{name}` is a full-stack application. The frontend is a "
            "TypeScript SPA, the backend exposes a REST API, and persistence "
            "uses a relational database. Code is organized by feature with a "
            "shared utilities layer."
        ),
        languages=languages,
        architecture=(
            "Layered architecture: presentation (UI) → application (services) → "
            "domain (models) → infrastructure (db/clients). Cross-cutting "
            "concerns (auth, logging) are handled via middleware. Consider "
            "extracting a clear API gateway and adding a caching layer."
        ),
        documentation=(
            "## Overview\n"
            f"{name} provides core CRUD flows with authentication.\n\n"
            "## Modules\n- `api/` — HTTP routes and controllers\n"
            "- `services/` — business logic\n- `models/` — data layer\n\n"
            "## Getting Started\nInstall dependencies, configure `.env`, run the dev server."
        ),
        improvements=[
            Improvement(area="Performance", suggestion="Add Redis caching for hot read paths.", impact="High"),
            Improvement(area="Testing", suggestion="Increase coverage on service layer to >80%.", impact="Medium"),
            Improvement(area="DX", suggestion="Adopt typed API client generated from OpenAPI.", impact="Medium"),
            Improvement(area="Observability", suggestion="Add structured logging + tracing.", impact="Medium"),
        ],
        security_issues=[
            SecurityIssue(severity="high", title="Secrets potentially committed", file=".env", recommendation="Move secrets to a manager; rotate any exposed keys."),
            SecurityIssue(severity="medium", title="Missing rate limiting on auth", file="api/auth", recommendation="Add IP-based throttling and account lockout."),
            SecurityIssue(severity="low", title="Verbose error responses", file="api/errors", recommendation="Return generic errors in production."),
        ],
    )

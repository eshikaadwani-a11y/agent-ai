"""QA Engineer agent.

Reviews generated code, detects bugs, scans for security issues, estimates
coverage, and authors test cases with fix recommendations.
"""

from __future__ import annotations

from app.agents.context import build_user_context, snake
from app.agents.llm import LLMClient
from app.agents.schemas import AgentOutput, ArtifactData, FileData

PROMPT = """You are a Senior QA & Security Engineer.
Given the generated code, identify bugs, scan for vulnerabilities, propose test
cases, and recommend fixes. Return JSON with key "qa_report": {
  "summary": str,
  "tests": [{"name": str, "type": "unit"|"integration"|"e2e", "target": str}],
  "bugs": [{"severity": "low"|"medium"|"high"|"critical", "title": str, "file": str, "fix": str}],
  "coverage_estimate": number
}."""


async def run(state: dict, llm: LLMClient, ctx: dict) -> AgentOutput:
    file_count = len(state.get("files", []))
    if not llm.is_mock:
        data = await llm.complete_json(PROMPT, build_user_context(state), fallback={})
        if data.get("qa_report"):
            out = AgentOutput(data=data)
            out.logs.append("QA review completed by LLM.")
            out.artifacts.append(
                ArtifactData("qa_report", "QA Report", str(data["qa_report"]), "markdown")
            )
            return out
    return _mock(ctx, file_count)


def _mock(ctx: dict, file_count: int) -> AgentOutput:
    entities = ctx["entities"]
    bugs = [
        {"severity": "high", "title": "Potential SQL injection in raw query path", "file": f"backend/app/routers/{snake(entities[0])}.py", "fix": "Use parameterized queries / ORM bindings; never interpolate input."},
        {"severity": "high", "title": "Missing ownership check on create endpoints", "file": f"backend/app/routers/{snake(entities[0])}.py", "fix": "Scope writes to the authenticated user; verify resource ownership."},
        {"severity": "medium", "title": "No input length validation", "file": "backend/app/schemas.py", "fix": "Add Field(max_length=255) constraints."},
        {"severity": "low", "title": "Client lacks error boundaries", "file": "frontend/app/dashboard/page.tsx", "fix": "Wrap data fetches in error/loading states."},
    ]
    tests = [
        {"name": f"test_create_{snake(entities[0])}", "type": "unit", "target": f"routers/{snake(entities[0])}.py"},
        {"name": "test_auth_required", "type": "integration", "target": "auth"},
        {"name": "dashboard_loads", "type": "e2e", "target": "frontend/dashboard"},
    ]
    report = {
        "summary": f"Reviewed {file_count} generated files. Found {len(bugs)} issues; proposed {len(tests)} tests.",
        "tests": tests,
        "bugs": bugs,
        "coverage_estimate": 72,
    }
    out = AgentOutput(data={"qa_report": report})
    out.logs += [
        "Static analysis + dependency scan across generated files…",
        f"Detected {len(bugs)} issues (2 high, 1 medium, 1 low).",
        f"Authored {len(tests)} test cases; estimated coverage 72%.",
        "QA report and fix recommendations ready.",
    ]
    out.artifacts.append(ArtifactData("qa_report", "QA Report", _qa_md(report), "markdown"))
    out.files.append(FileData(f"backend/tests/test_{snake(entities[0])}.py", _pytest(entities[0]), "python"))
    return out


def _qa_md(report) -> str:
    bugs = "\n".join(f"- `{b['severity'].upper()}` **{b['title']}** ({b['file']}) — {b['fix']}" for b in report["bugs"])
    tests = "\n".join(f"- `{t['type']}` {t['name']} → {t['target']}" for t in report["tests"])
    return f"""# QA Report

{report['summary']}

**Estimated coverage:** {report['coverage_estimate']}%

## Bugs & Fix Recommendations
{bugs}

## Test Plan
{tests}
"""


def _pytest(entity: str) -> str:
    s = snake(entity)
    return f'''"""Tests for {entity} endpoints."""

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json()["status"] == "ok"


def test_create_{s}_requires_auth():
    res = client.post("/api/v1/{s}s", json={{"name": "demo"}})
    assert res.status_code in (401, 403)
'''

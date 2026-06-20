"""Tests for stateless service-layer generators."""

from __future__ import annotations

import asyncio

from app.services.deployment import generate_plan
from app.services.refactor import RefactorRequest, refactor
from app.services.repo_analysis import analyze


def test_deployment_plan_has_core_artifacts():
    plan = generate_plan("Demo")
    filenames = {a.filename for a in plan.artifacts}
    assert any("Dockerfile" in f for f in filenames)
    assert any("ci.yml" in f for f in filenames)
    assert plan.env_vars


def test_refactor_returns_plan():
    result = asyncio.run(
        refactor(RefactorRequest(code="def f():\n  pass", instruction="scale it"))
    )
    assert result.refactored_code
    assert result.migration_plan
    assert result.changes


def test_repo_analysis_flags_security():
    analysis = asyncio.run(analyze("https://github.com/acme/widget"))
    assert analysis.summary
    assert analysis.security_issues

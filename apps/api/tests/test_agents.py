"""Tests for the multi-agent engine in deterministic mock mode."""

from __future__ import annotations

import asyncio

from app.agents.context import derive_context
from app.agents.llm import LLMClient
from app.agents.registry import RUNNERS
from app.models.types import AGENT_ORDER, AgentRole


def _run(role: AgentRole, state: dict, ctx: dict):
    llm = LLMClient()  # mock mode when no API keys are configured
    assert llm.is_mock
    return asyncio.run(RUNNERS[role](state, llm, ctx))


def test_derive_context_infers_food_delivery_entities():
    ctx = derive_context("Build a food delivery app for students", "saas")
    assert "Order" in ctx["entities"]
    assert ctx["slug"]
    assert ctx["title"]


def test_all_agents_registered():
    assert set(RUNNERS.keys()) == set(AGENT_ORDER)


def test_product_manager_produces_prd():
    ctx = derive_context("Build a CRM for realtors", "crm")
    out = _run(AgentRole.product_manager, {"prompt": "Build a CRM", "kind": "crm"}, ctx)
    kinds = {a.kind for a in out.artifacts}
    assert "prd" in kinds
    assert out.data["features"]
    assert out.logs


def test_backend_agent_generates_files():
    ctx = derive_context("Build a food delivery app", "saas")
    out = _run(AgentRole.backend, {"prompt": "Build a food delivery app", "kind": "saas"}, ctx)
    paths = [f.path for f in out.files]
    assert any(p.endswith("main.py") for p in paths)
    assert any("models.py" in p for p in paths)


def test_qa_agent_reports_bugs():
    ctx = derive_context("Build a social network", "social")
    out = _run(AgentRole.qa, {"prompt": "Build a social network", "kind": "social", "files": []}, ctx)
    report = out.data["qa_report"]
    assert report["bugs"]
    assert report["coverage_estimate"] > 0

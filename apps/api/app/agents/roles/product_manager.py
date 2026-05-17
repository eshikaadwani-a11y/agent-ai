"""Product Manager agent.

Turns a vague idea into a Product Requirements Document, a prioritized feature
list, user stories, and a milestone roadmap.
"""

from __future__ import annotations

from app.agents.context import build_user_context, bullets
from app.agents.llm import LLMClient
from app.agents.schemas import AgentOutput, ArtifactData

PROMPT = """You are a world-class Product Manager at a top startup.
Given a product idea, produce a crisp Product Requirements Document.
Return JSON with keys:
- "prd": {"vision": str, "problem": str, "target_users": [str], "success_metrics": [str], "milestones": [{"name": str, "goal": str}]}
- "features": [{"name": str, "description": str, "priority": "P0"|"P1"|"P2"}]
- "user_stories": [{"as_a": str, "i_want": str, "so_that": str, "acceptance": [str]}]
Be specific, opinionated, and realistic in scope."""


async def run(state: dict, llm: LLMClient, ctx: dict) -> AgentOutput:
    if not llm.is_mock:
        data = await llm.complete_json(PROMPT, build_user_context(state), fallback={})
        if data:
            out = AgentOutput(data=data)
            out.logs.append("Product requirements synthesized by LLM.")
            out.artifacts.append(
                ArtifactData("prd", "Product Requirements Document", str(data.get("prd", "")), "markdown")
            )
            return out
    return _mock(state["prompt"], ctx)


def _mock(prompt: str, ctx: dict) -> AgentOutput:
    title = ctx["title"]
    entities = ctx["entities"]
    features = [
        {"name": "User authentication & profiles", "description": "Email + OAuth sign-in, role-based access.", "priority": "P0"},
        {"name": f"{entities[0]} management", "description": f"Create, browse, and manage {entities[0].lower()} records.", "priority": "P0"},
        {"name": f"{entities[2]} workflow", "description": f"End-to-end {entities[2].lower()} lifecycle with status tracking.", "priority": "P0"},
        {"name": "Realtime notifications", "description": "In-app + push notifications for key events.", "priority": "P1"},
        {"name": "Analytics dashboard", "description": "Usage, growth, and engagement metrics.", "priority": "P1"},
        {"name": "Admin console", "description": "Moderation, configuration, and support tooling.", "priority": "P2"},
    ]
    stories = [
        {"as_a": "new user", "i_want": "to sign up in seconds", "so_that": "I can start immediately", "acceptance": ["OAuth + email", "Email verification", "Onboarding tour"]},
        {"as_a": "returning user", "i_want": f"to manage my {entities[2].lower()}s", "so_that": "I stay in control", "acceptance": ["List view", "Status filters", "Realtime updates"]},
        {"as_a": "admin", "i_want": "to view analytics", "so_that": "I can make decisions", "acceptance": ["KPIs", "Trends", "Export"]},
    ]
    prd = {
        "vision": f"{title} delivers a delightful, fast, and reliable experience for its users.",
        "problem": prompt.strip(),
        "target_users": ["Primary end-users", "Power users", "Administrators"],
        "success_metrics": ["Activation rate > 40%", "D30 retention > 25%", "p95 latency < 300ms"],
        "milestones": [
            {"name": "M1 — Foundation", "goal": "Auth, core data model, base UI"},
            {"name": "M2 — Core loop", "goal": f"{entities[2]} workflow end-to-end"},
            {"name": "M3 — Growth", "goal": "Analytics, notifications, polish"},
        ],
    }
    out = AgentOutput(data={"prd": prd, "features": features, "user_stories": stories})
    out.logs += [
        "Parsing natural-language request and extracting intent…",
        f"Identified product domain: {ctx['kind']} · entities {', '.join(entities)}",
        f"Drafted {len(features)} features across 3 milestones.",
        "PRD, feature list, and user stories ready.",
    ]
    out.artifacts += [
        ArtifactData("prd", "Product Requirements Document", _prd_md(title, prd, features, stories), "markdown"),
        ArtifactData("feature_list", "Feature List", bullets([f["name"] for f in features]), "markdown"),
    ]
    return out


def _prd_md(title, prd, features, stories) -> str:
    feat = "\n".join(f"- **{f['name']}** `{f['priority']}` — {f['description']}" for f in features)
    ms = "\n".join(f"- **{m['name']}**: {m['goal']}" for m in prd["milestones"])
    st = "\n".join(
        f"- As a **{s['as_a']}**, I want **{s['i_want']}**, so that {s['so_that']}." for s in stories
    )
    return f"""# {title} — Product Requirements Document

## Vision
{prd['vision']}

## Problem
{prd['problem']}

## Target Users
{bullets(prd['target_users'])}

## Success Metrics
{bullets(prd['success_metrics'])}

## Milestones
{ms}

## Features
{feat}

## User Stories
{st}
"""

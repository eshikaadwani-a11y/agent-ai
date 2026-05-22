"""UI Designer agent.

Produces a design system, wireframes for key screens, and a component tree.
"""

from __future__ import annotations

from app.agents.context import build_user_context
from app.agents.llm import LLMClient
from app.agents.schemas import AgentOutput, ArtifactData

PROMPT = """You are a Senior Product Designer (Linear/Vercel caliber).
Given the PRD and architecture, design the UI.
Return JSON with keys:
- "design_system": {"colors": {"primary": str, "background": str, "accent": str}, "typography": str, "radius": str, "principles": [str]}
- "wireframes": [{"screen": str, "description": str, "sections": [str]}]
- "component_tree": {"root": str, "children": [{"name": str, "children": [str]}]}
Aim for a polished, dark-mode, modern aesthetic."""


async def run(state: dict, llm: LLMClient, ctx: dict) -> AgentOutput:
    if not llm.is_mock:
        data = await llm.complete_json(PROMPT, build_user_context(state), fallback={})
        if data:
            out = AgentOutput(data=data)
            out.logs.append("Design system synthesized by LLM.")
            out.artifacts.append(
                ArtifactData("design_system", "Design System", str(data.get("design_system", "")), "markdown")
            )
            return out
    return _mock(ctx)


def _mock(ctx: dict) -> AgentOutput:
    design_system = {
        "colors": {"primary": "#6366f1", "background": "#0a0a0f", "accent": "#22d3ee"},
        "typography": "Geist Sans / Geist Mono, fluid scale",
        "radius": "0.75rem",
        "principles": ["Dark-first", "Generous whitespace", "Motion with purpose", "Accessible contrast"],
    }
    wireframes = [
        {"screen": "Dashboard", "description": "At-a-glance overview", "sections": ["Sidebar", "KPI cards", "Activity feed"]},
        {"screen": f"{ctx['entities'][0]} List", "description": "Browse + filter", "sections": ["Toolbar", "Data grid", "Detail drawer"]},
        {"screen": "Settings", "description": "Profile & preferences", "sections": ["Tabs", "Forms", "Danger zone"]},
    ]
    component_tree = {
        "root": "AppShell",
        "children": [
            {"name": "Sidebar", "children": ["NavItem", "WorkspaceSwitcher"]},
            {"name": "Topbar", "children": ["CommandPalette", "UserMenu"]},
            {"name": "PageContent", "children": ["KpiCard", "DataTable", "Drawer"]},
        ],
    }
    out = AgentOutput(data={"design_system": design_system, "wireframes": wireframes, "component_tree": component_tree})
    out.logs += [
        "Establishing design tokens and type scale…",
        f"Produced {len(wireframes)} wireframes and a component hierarchy.",
        "Design system ready (dark-first, indigo/cyan).",
    ]
    out.artifacts += [
        ArtifactData("design_system", "Design System", _design_md(ctx, design_system, wireframes), "markdown"),
        ArtifactData("component_tree", "Component Tree", _tree(component_tree), "text"),
    ]
    return out


def _design_md(ctx, ds, wf) -> str:
    wfs = "\n".join(f"- **{w['screen']}** — {w['description']} ({', '.join(w['sections'])})" for w in wf)
    return f"""# {ctx['title']} — Design System

## Tokens
- Primary: `{ds['colors']['primary']}`
- Background: `{ds['colors']['background']}`
- Accent: `{ds['colors']['accent']}`
- Radius: `{ds['radius']}`
- Type: {ds['typography']}

## Principles
{chr(10).join(f"- {p}" for p in ds['principles'])}

## Wireframes
{wfs}
"""


def _tree(node, depth=0) -> str:
    indent = "  " * depth
    label = node["root"] if "root" in node else node["name"]
    lines = [f"{indent}{label}"]
    for child in node.get("children", []):
        if isinstance(child, str):
            lines.append(f"{indent}  {child}")
        else:
            lines.append(_tree(child, depth + 1))
    return "\n".join(lines)

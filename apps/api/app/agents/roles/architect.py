"""System Architect agent.

Designs the system architecture, selects data stores, designs the API surface
and database schema, and recommends a scalability plan.
"""

from __future__ import annotations

from app.agents.context import build_user_context
from app.agents.llm import LLMClient
from app.agents.schemas import AgentOutput, ArtifactData, FileData

PROMPT = """You are a Principal Software Architect.
Given the PRD and feature list, design a scalable system.
Return JSON with keys:
- "architecture": {"overview": str, "components": [{"name": str, "responsibility": str}], "scalability": [str], "diagram": str (mermaid)}
- "api_design": [{"method": str, "path": str, "description": str, "auth": bool}]
- "db_schema": {"tables": [{"name": str, "columns": [{"name": str, "type": str, "notes": str}], "relationships": [str]}]}
Prefer PostgreSQL, FastAPI, Next.js. Include indexes and relationships."""


async def run(state: dict, llm: LLMClient, ctx: dict) -> AgentOutput:
    if not llm.is_mock:
        data = await llm.complete_json(PROMPT, build_user_context(state), fallback={})
        if data:
            out = AgentOutput(data=data)
            out.logs.append("Architecture synthesized by LLM.")
            out.artifacts.append(
                ArtifactData("architecture", "System Architecture", str(data.get("architecture", "")), "markdown")
            )
            return out
    return _mock(ctx)


def _mock(ctx: dict) -> AgentOutput:
    entities = ctx["entities"]
    components = [
        {"name": "Next.js Web App", "responsibility": "SSR/CSR UI, auth session, realtime client"},
        {"name": "FastAPI Service", "responsibility": "REST + WebSocket API, business logic"},
        {"name": "PostgreSQL", "responsibility": "Primary relational store"},
        {"name": "Redis", "responsibility": "Cache, rate limiting, pub/sub for realtime"},
        {"name": "ChromaDB", "responsibility": "Vector memory for RAG"},
        {"name": "Object Storage", "responsibility": "User uploads & media (Supabase)"},
    ]
    diagram = _diagram()
    api_design = [
        {"method": "POST", "path": "/auth/login", "description": "Authenticate user", "auth": False},
        {"method": "GET", "path": f"/{entities[0].lower()}s", "description": f"List {entities[0].lower()}s", "auth": True},
        {"method": "POST", "path": f"/{entities[0].lower()}s", "description": f"Create {entities[0].lower()}", "auth": True},
        {"method": "GET", "path": f"/{entities[2].lower()}s", "description": f"List {entities[2].lower()}s", "auth": True},
        {"method": "POST", "path": f"/{entities[2].lower()}s", "description": f"Create {entities[2].lower()}", "auth": True},
        {"method": "GET", "path": "/analytics/summary", "description": "Dashboard metrics", "auth": True},
    ]
    db_schema = {
        "tables": [
            {"name": "users", "columns": [
                {"name": "id", "type": "uuid", "notes": "PK"},
                {"name": "email", "type": "varchar(255)", "notes": "unique, indexed"},
                {"name": "created_at", "type": "timestamptz", "notes": "default now()"},
            ], "relationships": [f"1—N {entities[0].lower()}s"]},
        ]
    }
    for e in entities:
        db_schema["tables"].append({
            "name": f"{e.lower()}s",
            "columns": [
                {"name": "id", "type": "uuid", "notes": "PK"},
                {"name": "user_id", "type": "uuid", "notes": "FK users.id, indexed"},
                {"name": "name", "type": "varchar(255)", "notes": ""},
                {"name": "status", "type": "varchar(32)", "notes": "indexed"},
                {"name": "created_at", "type": "timestamptz", "notes": "default now()"},
            ],
            "relationships": ["N—1 users"],
        })

    out = AgentOutput(data={"architecture": {"components": components, "diagram": diagram}, "api_design": api_design, "db_schema": db_schema})
    out.logs += [
        "Selecting data stores and service boundaries…",
        "Chose PostgreSQL (relational core) + Redis (cache/realtime) + ChromaDB (memory).",
        f"Designed {len(api_design)} REST endpoints and {len(db_schema['tables'])} tables.",
        "Architecture diagram and schema ready.",
    ]
    out.artifacts += [
        ArtifactData("architecture", "System Architecture", _arch_md(ctx, components, api_design), "markdown"),
        ArtifactData("diagram", "Architecture Diagram (Mermaid)", diagram, "mermaid"),
        ArtifactData("api_design", "API Design", _api_md(api_design), "markdown"),
    ]
    out.files += [FileData("db/schema.sql", _schema_sql(db_schema), "sql")]
    return out


def _diagram() -> str:
    return """graph TD
    U[User Browser] -->|HTTPS| W[Next.js Web App]
    W -->|REST| A[FastAPI Service]
    W -->|WebSocket| A
    A --> P[(PostgreSQL)]
    A --> R[(Redis)]
    A --> C[(ChromaDB)]
    A --> S[Supabase Storage]
    A --> L[LLM Provider]
"""


def _arch_md(ctx, components, api) -> str:
    comp = "\n".join(f"- **{c['name']}** — {c['responsibility']}" for c in components)
    return f"""# {ctx['title']} — System Architecture

## Overview
A modular, horizontally scalable architecture with a Next.js frontend, a
FastAPI service layer, PostgreSQL for durable state, Redis for caching and
realtime fan-out, and ChromaDB for vector memory.

## Components
{comp}

## Scalability Plan
- Stateless API behind a load balancer; scale horizontally.
- Read replicas + connection pooling (PgBouncer) for Postgres.
- Redis for hot-path caching and WebSocket pub/sub across instances.
- CDN + edge caching for the web tier (Vercel).

## API Surface
{len(api)} endpoints — see the API Design artifact.
"""


def _api_md(api) -> str:
    rows = "\n".join(
        f"| `{e['method']}` | `{e['path']}` | {e['description']} | {'auth' if e['auth'] else '-'} |"
        for e in api
    )
    return "| Method | Path | Description | Auth |\n|---|---|---|---|\n" + rows


def _schema_sql(schema) -> str:
    parts = ["-- Generated database schema", 'CREATE EXTENSION IF NOT EXISTS "uuid-ossp";', ""]
    for t in schema["tables"]:
        cols = []
        for c in t["columns"]:
            line = f"    {c['name']} {c['type']}"
            if "PK" in c["notes"]:
                line += " PRIMARY KEY DEFAULT uuid_generate_v4()"
            cols.append(line)
        parts.append(f"CREATE TABLE {t['name']} (\n" + ",\n".join(cols) + "\n);\n")
    return "\n".join(parts)

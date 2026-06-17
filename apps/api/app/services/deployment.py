"""Deployment Center service.

Generates a deployment plan with concrete artifacts (Dockerfile, CI/CD,
Railway + Vercel configs) and the required environment variables.
"""

from __future__ import annotations

from app.schemas.deployment import DeploymentArtifact, DeploymentPlan, EnvVar

_BACKEND_DOCKERFILE = """FROM python:3.11-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
"""

_CI_YAML = """name: CI
on:
  push: { branches: [main] }
  pull_request:
jobs:
  api:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.11" }
      - run: pip install -r apps/api/requirements.txt ruff pytest
      - run: ruff check apps/api
      - run: pytest apps/api -q
  web:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: pnpm/action-setup@v4
        with: { version: 9 }
      - uses: actions/setup-node@v4
        with: { node-version: 20, cache: pnpm }
      - run: pnpm install --frozen-lockfile
      - run: pnpm --filter @forgeos/web lint
      - run: pnpm --filter @forgeos/web build
"""

_RAILWAY_JSON = """{
  "$schema": "https://railway.app/railway.schema.json",
  "build": { "builder": "DOCKERFILE", "dockerfilePath": "Dockerfile" },
  "deploy": {
    "startCommand": "uvicorn app.main:app --host 0.0.0.0 --port $PORT",
    "healthcheckPath": "/health",
    "restartPolicyType": "ON_FAILURE"
  }
}
"""

_VERCEL_JSON = """{
  "$schema": "https://openapi.vercel.sh/vercel.json",
  "framework": "nextjs",
  "buildCommand": "pnpm build",
  "installCommand": "pnpm install",
  "env": { "NEXT_PUBLIC_API_URL": "@forgeos_api_url" }
}
"""


def generate_plan(project_name: str = "your project") -> DeploymentPlan:
    return DeploymentPlan(
        summary=(
            f"Deploy {project_name} with the frontend on Vercel (edge-cached, "
            "global CDN) and the backend + PostgreSQL on Railway. CI runs lint, "
            "tests, and build on every push."
        ),
        steps=[
            "Provision a PostgreSQL plugin on Railway and copy its connection URL.",
            "Create a Railway service from the repo; it builds the API Dockerfile.",
            "Set backend env vars (DATABASE_URL, SECRET_KEY, LLM keys) in Railway.",
            "Import the repo into Vercel; set the project root to apps/web.",
            "Set NEXT_PUBLIC_API_URL in Vercel to the Railway API URL.",
            "Push to main — GitHub Actions runs CI, then Vercel + Railway deploy.",
        ],
        artifacts=[
            DeploymentArtifact(filename="apps/api/Dockerfile", description="Backend container image", content=_BACKEND_DOCKERFILE, language="dockerfile"),
            DeploymentArtifact(filename=".github/workflows/ci.yml", description="CI pipeline (lint, test, build)", content=_CI_YAML, language="yaml"),
            DeploymentArtifact(filename="apps/api/railway.json", description="Railway deploy config", content=_RAILWAY_JSON, language="json"),
            DeploymentArtifact(filename="apps/web/vercel.json", description="Vercel deploy config", content=_VERCEL_JSON, language="json"),
        ],
        env_vars=[
            EnvVar(key="DATABASE_URL", description="PostgreSQL connection string", required=True, example="postgresql+asyncpg://user:pass@host:5432/db"),
            EnvVar(key="SECRET_KEY", description="App secret for signing tokens", required=True),
            EnvVar(key="OPENAI_API_KEY", description="OpenAI key (optional; mock mode if absent)", required=False),
            EnvVar(key="ANTHROPIC_API_KEY", description="Anthropic key (optional)", required=False),
            EnvVar(key="NEXT_PUBLIC_API_URL", description="Public URL of the backend API", required=True, example="https://api.up.railway.app"),
            EnvVar(key="SUPABASE_URL", description="Supabase project URL", required=False),
            EnvVar(key="SUPABASE_SERVICE_KEY", description="Supabase service role key", required=False),
        ],
    )

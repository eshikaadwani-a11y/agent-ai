<div align="center">

# ⚙️ ForgeOS

### Multi-Agent Autonomous Software Engineering Platform

**Describe what you want. A team of AI engineers plans, designs, generates, tests, and improves it — autonomously.**

[![Next.js](https://img.shields.io/badge/Next.js-15-black?logo=next.js)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-MultiAgent-1C3C3C)](https://langchain-ai.github.io/langgraph/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791?logo=postgresql)](https://www.postgresql.org/)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector_Memory-FF6F61)](https://www.trychroma.com/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript)](https://www.typescriptlang.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

---

## What is ForgeOS?

ForgeOS is an AI-powered multi-agent platform that autonomously **plans, designs, generates, tests, and improves** software projects from natural-language requirements.

Give it a sentence:

> _"Build a food delivery app for college students."_

and a coordinated team of specialized AI agents produces a complete engineering deliverable — requirements, architecture, design system, backend + frontend code, and a QA report — streamed to you live, the way a real engineering org would operate.

The experience is inspired by **Devin, Cursor, Bolt.new, Lovable, and Replit Agent**, with a UI bar set by **Linear, Vercel, Stripe, and Notion**.

## The Multi-Agent Engineering Team

ForgeOS orchestrates six specialized agents using a **LangGraph state machine**. Each agent has a focused responsibility and produces concrete artifacts that flow downstream.

| Agent | Responsibility | Artifacts |
|-------|----------------|-----------|
| 🧭 **Product Manager** | Understands requirements, defines milestones & roadmap | PRD, Feature List, User Stories |
| 🏛️ **System Architect** | Designs architecture, selects data stores, plans scale | Architecture Diagram, API Design, DB Schema |
| 🎨 **UI Designer** | Builds design system, layouts, component hierarchy | Design Spec, Wireframes, Component Tree |
| ⚙️ **Backend Engineer** | Generates APIs, services, models, auth | Backend source code |
| 💻 **Frontend Engineer** | Generates responsive UI, state management | Frontend source code |
| 🧪 **QA Engineer** | Detects bugs, scans for vulnerabilities, writes tests | Test reports, Fix recommendations |

```
User Request → Product Manager → Architect → UI Designer → Backend → Frontend → QA
```

Progress, logs, and artifacts stream to the UI over WebSockets — **GitHub Actions meets AI agents.**

## Feature Highlights

- **Natural-language project generation** — SaaS apps, e-commerce, social, learning, AI tools, dashboards, CRMs.
- **Project workspace** — create/edit/delete projects, project history, and an activity timeline.
- **Live agent timeline** — watch each agent's status, progress, logs, and artifacts as they execute.
- **Long-term memory (RAG)** — agents remember past projects, decisions, and preferences via a **ChromaDB** vector store (with a pgvector fallback).
- **Repository intelligence** — analyze a GitHub repo: architecture explanation, docs, dependency mapping, security findings.
- **Autonomous refactoring** — _"Make this application scalable"_ → suggested changes, refactored code, migration plan.
- **Deployment engine** — generates Dockerfile, docker-compose, GitHub Actions, Railway + Vercel configs.
- **Analytics dashboard** — projects generated, tokens consumed, agent performance, success rate.

## Architecture

```
                          ForgeOS

                     Next.js Frontend
                            │
                            ▼
                      FastAPI Backend
                            │
              ┌─────────────┼─────────────┐
              ▼             ▼             ▼
         PostgreSQL      ChromaDB       Redis
              │
              ▼
       Multi-Agent Engine (LangGraph)
              │
      ┌───────┼────────┐
      ▼       ▼        ▼
     PM   Architect   UI
      ▼       ▼        ▼
  Backend  Frontend   QA

      Deploy: Vercel (web) · Railway (api + db)
```

## Tech Stack

**Frontend:** Next.js 15 (App Router) · TypeScript · Tailwind CSS · Framer Motion · shadcn/ui · TanStack Query · Zustand
**Backend:** FastAPI · LangGraph · LangChain · SQLAlchemy 2 · Pydantic v2 · JWT auth
**Data:** PostgreSQL 16 · ChromaDB (vector memory) · Redis (cache + realtime fan-out)
**AI:** OpenAI / Anthropic Claude · multi-agent orchestration · RAG
**Deploy:** Vercel (frontend) · Railway (backend + Postgres) · Docker

## Monorepo Layout

```
forgeos/
├── apps/
│   ├── web/          # Next.js 15 frontend
│   └── api/          # FastAPI backend + agents
├── packages/
│   └── shared/       # Shared TypeScript contracts
├── infra/            # Deployment & infra (docker, railway, vercel, db)
├── docker-compose.yml
└── README.md
```

## Quick Start

```bash
git clone https://github.com/<you>/forgeos.git
cd forgeos
cp apps/api/.env.example apps/api/.env
cp apps/web/.env.example apps/web/.env.local
docker compose up --build
# Web → http://localhost:3000
# API → http://localhost:8000/docs
```

Or run locally:

```bash
# Backend
cd apps/api && uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Frontend
cd apps/web && pnpm install && pnpm dev
```

> **No API key? No problem.** Without `OPENAI_API_KEY`/`ANTHROPIC_API_KEY`, ForgeOS runs in **deterministic mock mode** — every agent produces realistic structured artifacts so you can demo the full pipeline offline.

## Project Milestones

ForgeOS was built milestone-by-milestone (see the commit history):

1. Foundation — architecture, auth, dashboard shell
2. Project workspace — CRUD, history, activity timeline
3. Product Manager agent — PRD generation
4. System Architect agent — architecture & schema
5. UI Designer agent — design system & components
6. Backend Engineer agent — API/code generation
7. Frontend Engineer agent — UI code generation
8. QA agent — testing, bug & security detection
9. Multi-agent orchestration — LangGraph workflow engine
10. Memory system — long-term ChromaDB memory
11. Repository analysis — codebase intelligence
12. Autonomous refactoring — code improvement
13. Deployment engine — Docker/CI/CD generation
14. Analytics dashboard — platform metrics
15. Production UI — command palette, glassmorphism, motion

## License

MIT © ForgeOS

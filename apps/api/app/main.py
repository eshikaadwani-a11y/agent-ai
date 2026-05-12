"""ForgeOS — FastAPI application entrypoint."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.router import api_router
from app.core.config import settings
from app.core.logging import configure_logging, get_logger
from app.db.session import init_db

configure_logging()
log = get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info("startup", provider=settings.effective_provider, env=settings.environment)
    try:
        await init_db()
    except Exception as exc:  # pragma: no cover - DB may be unavailable in some envs
        log.warning("db_init_skipped", error=str(exc))
    yield
    log.info("shutdown")


app = FastAPI(
    title=settings.project_name,
    version="0.1.0",
    description="Autonomous software engineering agent — multi-agent code generation.",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.api_v1_prefix)


@app.get("/health", tags=["meta"])
async def health() -> JSONResponse:
    return JSONResponse(
        {
            "status": "ok",
            "service": settings.project_name,
            "version": "0.1.0",
            "provider": settings.effective_provider,
        }
    )


@app.get("/", tags=["meta"])
async def root() -> dict[str, str]:
    return {"message": "ForgeOS API. See /docs for the interactive reference."}

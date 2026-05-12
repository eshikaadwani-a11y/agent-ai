-- ForgeOS — database bootstrap
-- Enables the pgvector extension used by the RAG memory store.
-- Tables themselves are created/managed by SQLAlchemy + Alembic.

CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

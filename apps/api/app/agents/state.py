"""Shared LangGraph state for the engineering pipeline."""

from __future__ import annotations

from typing import Annotated, TypedDict

from app.agents.schemas import FileData


def _merge_files(left: list[FileData], right: list[FileData]) -> list[FileData]:
    return [*left, *right]


class GraphState(TypedDict, total=False):
    # Inputs
    project_id: str
    prompt: str
    kind: str
    memory_context: str

    # Product Manager outputs
    prd: dict
    features: list[dict]
    user_stories: list[dict]

    # Architect outputs
    architecture: dict
    api_design: list[dict]
    db_schema: dict

    # Designer outputs
    design_system: dict
    wireframes: list[dict]
    component_tree: dict

    # Engineering outputs (accumulated)
    files: Annotated[list[FileData], _merge_files]

    # QA outputs
    qa_report: dict

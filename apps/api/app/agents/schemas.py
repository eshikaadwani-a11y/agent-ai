"""Internal data structures passed between agents and the orchestrator."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class ArtifactData:
    kind: str
    title: str
    content: str
    language: str | None = None


@dataclass
class FileData:
    path: str
    content: str
    language: str = "text"

    @property
    def bytes(self) -> int:
        return len(self.content.encode("utf-8"))


@dataclass
class AgentOutput:
    """Everything an agent produces in a single run."""

    logs: list[str] = field(default_factory=list)
    artifacts: list[ArtifactData] = field(default_factory=list)
    files: list[FileData] = field(default_factory=list)
    # Free-form structured data shared downstream in the graph state.
    data: dict = field(default_factory=dict)

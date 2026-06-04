"""LangGraph state machine wiring the six agents in sequence.

    PM → Architect → Designer → Backend → Frontend → QA

The node callables are injected by the orchestrator so each step can persist
results and stream realtime events as it executes. If LangGraph is unavailable
the orchestrator falls back to a sequential runner with identical semantics.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable

from app.agents.state import GraphState
from app.models.types import AGENT_ORDER, AgentRole

NodeFn = Callable[[GraphState], Awaitable[dict]]


def build_graph(nodes: dict[AgentRole, NodeFn]):
    """Compile a LangGraph ``StateGraph`` from injected node callables."""
    from langgraph.graph import END, START, StateGraph

    graph = StateGraph(GraphState)

    for role in AGENT_ORDER:
        graph.add_node(role.value, nodes[role])

    graph.add_edge(START, AGENT_ORDER[0].value)
    for prev, nxt in zip(AGENT_ORDER, AGENT_ORDER[1:]):
        graph.add_edge(prev.value, nxt.value)
    graph.add_edge(AGENT_ORDER[-1].value, END)

    return graph.compile()

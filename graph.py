"""LangGraph wiring: Researcher → Analyst → Coder → Writer → [human] → end/revise."""
from __future__ import annotations

from langgraph.graph import END, StateGraph

from src.agents.analyst import analyst_node
from src.agents.coder import coder_node
from src.agents.researcher import researcher_node
from src.agents.writer import writer_node
from src.checkpointer import get_checkpointer
from src.human_loop import approval_node
from src.state import CrewState

MAX_RETRIES = 2


def _should_retry(state: CrewState) -> str:
    """Router: if the latest agent step errored and we have retries left, loop back."""
    errors = state.get("errors", [])
    retry = state.get("retry_count", 0)
    if errors and retry < MAX_RETRIES:
        # The error list has names prefixed — naive recovery: retry the researcher
        return "retry"
    return "continue"


def _after_approval(state: CrewState) -> str:
    """Router after human decision: approved → end, else → rewrite."""
    if state.get("approved"):
        return END
    if state.get("feedback") == "REJECTED":
        return END
    return "writer"


def _bump_retry(state: CrewState) -> dict:
    return {"retry_count": state.get("retry_count", 0) + 1}


def build_graph(use_checkpointer: bool = True):
    """Build and compile the crew graph."""
    g = StateGraph(CrewState)

    g.add_node("researcher", researcher_node)
    g.add_node("analyst", analyst_node)
    g.add_node("coder", coder_node)
    g.add_node("writer", writer_node)
    g.add_node("approval", approval_node)
    g.add_node("bump_retry", _bump_retry)

    g.set_entry_point("researcher")

    # Researcher → Analyst (with retry on empty sources)
    g.add_conditional_edges(
        "researcher",
        _should_retry,
        {"retry": "bump_retry", "continue": "analyst"},
    )
    g.add_edge("bump_retry", "researcher")

    # Straight line through the pipeline
    g.add_edge("analyst", "coder")
    g.add_edge("coder", "writer")
    g.add_edge("writer", "approval")

    # Human-in-loop: approval routes to end or back to writer
    g.add_conditional_edges(
        "approval",
        _after_approval,
        {END: END, "writer": "writer"},
    )

    checkpointer = get_checkpointer() if use_checkpointer else None
    # interrupt_before the approval node so the CLI can collect human input
    return g.compile(
        checkpointer=checkpointer,
        interrupt_before=["approval"],
    )

"""Researcher agent: fetches domain sources from arXiv + web search."""
from __future__ import annotations

from rich.console import Console

from src.state import CrewState
from src.tools.search import search_all

console = Console()


def researcher_node(state: CrewState) -> dict:
    """Fetch sources for the task. No LLM needed — tool-only agent."""
    task = state["task"]
    console.print(f"[cyan]> [Researcher][/cyan] searching for: [bold]{task}[/bold]")

    try:
        sources = search_all(task)
    except Exception as e:
        return {
            "sources": [],
            "errors": [f"Researcher: {e}"],
        }

    if not sources:
        return {
            "sources": [],
            "errors": ["Researcher: no sources found"],
        }

    console.print(f"[cyan]> [Researcher][/cyan] {len(sources)} domain sources fetched")
    return {"sources": sources}

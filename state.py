"""Shared state passed between agents in the LangGraph workflow."""
from __future__ import annotations

from typing import Annotated, TypedDict
from operator import add


class Source(TypedDict):
    """A single source fetched by the Researcher."""
    title: str
    url: str
    snippet: str
    score: float  # populated by Analyst (0.0 until scored)


class CrewState(TypedDict, total=False):
    """Global state flowing through the graph."""
    # Input
    task: str                              # e.g. "market_research" (topic query)

    # Researcher output
    sources: list[Source]                  # raw fetched sources

    # Analyst output
    top_sources: list[Source]              # relevance-scored top N
    analysis_summary: str                  # short synthesis

    # Coder output
    script_path: str                       # path to generated analysis_script.py
    script_description: str

    # Writer output
    report: str                            # final markdown report
    report_word_count: int
    report_path: str

    # Human-in-loop
    approved: bool                         # set after approval checkpoint
    feedback: str                          # optional human feedback on the report

    # Error tracking
    errors: Annotated[list[str], add]      # accumulates across retries
    retry_count: int

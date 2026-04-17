"""Analyst agent: scores sources for relevance, picks top N, writes synthesis."""
from __future__ import annotations

import json
import re

from rich.console import Console

from src.agents.llm import get_llm
from src.state import CrewState, Source

console = Console()

TOP_N = 12

SCORING_SYSTEM = """You are a research analyst evaluating sources for an AI/ML research report.
Score each source from 0.0 to 1.0 based on:
- Relevance to the query
- Credibility (peer-reviewed > reputable blogs > random posts)
- Recency for fast-moving topics
- Depth of content

Return ONLY a JSON array: [{"index": 0, "score": 0.85}, ...]
No prose, no code fences, no explanation. Just the JSON array.
"""

SYNTHESIS_SYSTEM = """You are a research analyst. Given a list of top sources about an AI/ML topic,
write a 4-6 sentence synthesis identifying the main themes, agreements, disagreements, and gaps.
Be concrete. No filler."""


def _extract_json_array(text: str) -> list:
    """Robustly extract a JSON array from LLM output."""
    # Try fenced block first
    m = re.search(r"```(?:json)?\s*(\[.*?\])\s*```", text, re.DOTALL)
    if m:
        return json.loads(m.group(1))
    # Try raw array
    m = re.search(r"\[[\s\S]*\]", text)
    if m:
        return json.loads(m.group(0))
    raise ValueError(f"No JSON array found in: {text[:200]}")


def analyst_node(state: CrewState) -> dict:
    sources = state.get("sources", [])
    if not sources:
        return {"errors": ["Analyst: no sources to score"], "top_sources": []}

    llm = get_llm(temperature=0.2)

    # Build compact payload for scoring (LLMs choke on huge JSON)
    payload = [
        {"index": i, "title": s["title"], "snippet": s["snippet"][:250]}
        for i, s in enumerate(sources)
    ]

    try:
        resp = llm.invoke([
            ("system", SCORING_SYSTEM),
            ("user", f"Query: {state['task']}\n\nSources:\n{json.dumps(payload, ensure_ascii=False)}"),
        ])
        scores = _extract_json_array(resp.content)
    except Exception as e:
        return {"errors": [f"Analyst scoring: {e}"], "top_sources": []}

    # Apply scores
    scored: list[Source] = []
    for entry in scores:
        idx = entry.get("index")
        if idx is None or idx >= len(sources):
            continue
        s = dict(sources[idx])
        s["score"] = float(entry.get("score", 0.0))
        scored.append(s)  # type: ignore[arg-type]

    # Fallback: if scoring returned nothing, keep originals
    if not scored:
        scored = sources

    scored.sort(key=lambda x: x["score"], reverse=True)
    top = scored[:TOP_N]

    console.print(f"[magenta]> [Analyst][/magenta] Relevance scored: top {len(top)}")

    # Synthesis pass
    titles_and_snippets = "\n\n".join(
        f"[{i+1}] {s['title']}\n{s['snippet']}" for i, s in enumerate(top)
    )
    try:
        syn = llm.invoke([
            ("system", SYNTHESIS_SYSTEM),
            ("user", f"Topic: {state['task']}\n\nTop sources:\n{titles_and_snippets}"),
        ])
        summary = syn.content.strip()
    except Exception as e:
        summary = ""
        return {
            "top_sources": top,
            "analysis_summary": "",
            "errors": [f"Analyst synthesis: {e}"],
        }

    return {"top_sources": top, "analysis_summary": summary}

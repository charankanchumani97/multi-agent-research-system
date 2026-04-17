"""Writer agent: produces the final markdown report."""
from __future__ import annotations

from rich.console import Console

from src.agents.llm import get_llm
from src.state import CrewState
from src.tools.file_writer import write_report

console = Console()

WRITER_SYSTEM = """You are a technical writer producing a research report on an AI/ML topic.

Structure:
1. # Title
2. ## Executive Summary (3-4 sentences)
3. ## Key Themes (3-5 themes with supporting sources cited as [1], [2], ...)
4. ## Open Questions & Gaps
5. ## Recommendations for Further Reading
6. ## Sources (numbered list with title + URL)

Rules:
- Target 1000-1400 words
- Cite sources inline as [N] matching the Sources list
- Be specific. Avoid hedge words ("many", "various", "some").
- If human feedback was provided, address it directly.
- Return markdown only, no preamble."""


def writer_node(state: CrewState) -> dict:
    task = state["task"]
    summary = state.get("analysis_summary", "")
    top = state.get("top_sources", [])
    feedback = state.get("feedback", "")

    if not top:
        return {"errors": ["Writer: no top sources to write about"]}

    sources_block = "\n\n".join(
        f"[{i+1}] {s['title']}\nURL: {s['url']}\nScore: {s['score']:.2f}\n{s['snippet']}"
        for i, s in enumerate(top)
    )

    user_msg = (
        f"Topic: {task}\n\n"
        f"Analyst synthesis:\n{summary}\n\n"
        f"Sources (use these numbers for citations):\n{sources_block}\n"
    )
    if feedback:
        user_msg += f"\n\nREVISION REQUESTED — address this feedback:\n{feedback}\n"

    llm = get_llm(temperature=0.5)

    try:
        resp = llm.invoke([("system", WRITER_SYSTEM), ("user", user_msg)])
        report = resp.content.strip()
    except Exception as e:
        return {"errors": [f"Writer: {e}"]}

    path = write_report(task, report)
    word_count = len(report.split())
    console.print(f"[yellow]> [Writer][/yellow] Report: {word_count:,} words ✓")

    return {
        "report": report,
        "report_word_count": word_count,
        "report_path": str(path),
    }

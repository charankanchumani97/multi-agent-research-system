"""Coder agent: generates a runnable Python analysis script for the task."""
from __future__ import annotations

from rich.console import Console

from src.agents.llm import get_llm
from src.state import CrewState
from src.tools.file_writer import strip_code_fences, write_script

console = Console()

CODER_SYSTEM = """You are a Python engineer. Given a research topic and an analysis summary,
write a SINGLE self-contained Python script that a reader could run to explore the topic further.

Guidelines:
- Use only the Python standard library + pandas + matplotlib (assume installed)
- Include a main() function and `if __name__ == "__main__"` guard
- Add a short docstring at the top explaining what the script does
- The script should DEMONSTRATE an analysis concept — e.g. plot a trend, compute a metric,
  simulate a small experiment related to the topic
- Keep it under 80 lines
- Do NOT include any prose outside the code. Return only the Python code, optionally in a ```python fence."""


def coder_node(state: CrewState) -> dict:
    task = state["task"]
    summary = state.get("analysis_summary", "")

    llm = get_llm(temperature=0.4)

    try:
        resp = llm.invoke([
            ("system", CODER_SYSTEM),
            ("user", f"Topic: {task}\n\nAnalysis summary:\n{summary}\n\nGenerate the script."),
        ])
        code = strip_code_fences(resp.content, language="python")
    except Exception as e:
        return {"errors": [f"Coder: {e}"]}

    path = write_script(task, code)
    console.print(f"[green]> [Coder][/green] {path.name} ✓")

    return {
        "script_path": str(path),
        "script_description": f"Analysis script exploring {task}",
    }

"""Safe file writing utilities for Coder and Writer outputs."""
from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

OUTPUTS_DIR = Path(__file__).resolve().parent.parent.parent / "outputs"


def _slug(s: str, maxlen: int = 40) -> str:
    s = re.sub(r"[^a-zA-Z0-9_-]+", "_", s.strip().lower())
    return s[:maxlen].strip("_") or "task"


def write_script(task: str, code: str) -> Path:
    """Write generated Python analysis script to outputs/."""
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = OUTPUTS_DIR / f"analysis_{_slug(task)}_{ts}.py"
    path.write_text(code, encoding="utf-8")
    return path


def write_report(task: str, markdown: str) -> Path:
    """Write final markdown report to outputs/."""
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = OUTPUTS_DIR / f"report_{_slug(task)}_{ts}.md"
    path.write_text(markdown, encoding="utf-8")
    return path


def strip_code_fences(text: str, language: str = "python") -> str:
    """Strip ```python ... ``` fences if the LLM wrapped the code in them."""
    pattern = rf"```(?:{language})?\s*\n?(.*?)```"
    match = re.search(pattern, text, re.DOTALL)
    return match.group(1).strip() if match else text.strip()

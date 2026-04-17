"""Smoke tests — don't hit the API, just verify wiring."""
from __future__ import annotations

from src.graph import build_graph
from src.state import CrewState, Source
from src.tools.file_writer import strip_code_fences


def test_graph_compiles():
    g = build_graph(use_checkpointer=False)
    assert g is not None


def test_state_schema():
    s: CrewState = {"task": "test", "retry_count": 0, "errors": []}
    assert s["task"] == "test"


def test_source_typed_dict():
    src: Source = {"title": "t", "url": "u", "snippet": "s", "score": 0.5}
    assert src["score"] == 0.5


def test_strip_code_fences_with_python():
    raw = "```python\nprint('hi')\n```"
    assert strip_code_fences(raw) == "print('hi')"


def test_strip_code_fences_no_fence():
    raw = "print('hi')"
    assert strip_code_fences(raw) == "print('hi')"

"""Shared LLM factory for all agents."""
from __future__ import annotations

import os
from functools import lru_cache

from langchain_anthropic import ChatAnthropic


@lru_cache(maxsize=1)
def get_llm(temperature: float = 0.3) -> ChatAnthropic:
    """Return a configured Claude Sonnet client. Cached per process."""
    model = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-5-20250929")
    return ChatAnthropic(
        model=model,
        temperature=temperature,
        max_tokens=4096,
        timeout=60,
    )

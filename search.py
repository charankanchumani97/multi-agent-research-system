"""Search tools. Combines arXiv (for papers) and DuckDuckGo (for general web)."""
from __future__ import annotations

import arxiv
from duckduckgo_search import DDGS

from src.state import Source


def search_arxiv(query: str, max_results: int = 15) -> list[Source]:
    """Search arXiv for AI/ML papers matching the query."""
    sources: list[Source] = []
    try:
        search = arxiv.Search(
            query=query,
            max_results=max_results,
            sort_by=arxiv.SortCriterion.Relevance,
        )
        for result in search.results():
            sources.append(Source(
                title=result.title.strip(),
                url=result.entry_id,
                snippet=result.summary.strip()[:500],
                score=0.0,
            ))
    except Exception as e:
        # Non-fatal — we'll fall back to web search
        print(f"[arxiv warning] {e}")
    return sources


def search_web(query: str, max_results: int = 20) -> list[Source]:
    """Search the web via DuckDuckGo for blogs, news, and non-paper sources."""
    sources: list[Source] = []
    try:
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=max_results):
                sources.append(Source(
                    title=r.get("title", "").strip(),
                    url=r.get("href", "").strip(),
                    snippet=r.get("body", "").strip()[:500],
                    score=0.0,
                ))
    except Exception as e:
        print(f"[web search warning] {e}")
    return sources


def search_all(query: str) -> list[Source]:
    """Combined search. Tries arXiv first (papers), then web (context)."""
    papers = search_arxiv(query, max_results=15)
    web = search_web(f"{query} AI research", max_results=20)

    # Deduplicate on URL
    seen = set()
    combined: list[Source] = []
    for s in papers + web:
        if s["url"] and s["url"] not in seen:
            seen.add(s["url"])
            combined.append(s)
    return combined

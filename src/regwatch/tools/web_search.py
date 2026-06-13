"""External-context tool for the researcher agent.

Uses Tavily if TAVILY_API_KEY is set; otherwise returns a deterministic mock so the
graph still runs. This is your seam for "connected to enterprise systems" — swap the
mock for a real news/regulatory feed later.
"""

from __future__ import annotations

from ..config import settings


def web_search(query: str, max_results: int = 3) -> str:
    if not settings.tavily_api_key:
        return _mock_search(query)

    from tavily import TavilyClient

    client = TavilyClient(api_key=settings.tavily_api_key)
    resp = client.search(query=query, max_results=max_results)
    lines = [f"- {r['title']}: {r['content'][:200]}" for r in resp.get("results", [])]
    return "\n".join(lines) or _mock_search(query)


def _mock_search(query: str) -> str:
    return (
        f"[MOCK SEARCH for {query!r}] No live source configured. "
        "Treat the regulation text itself as the primary source and reason from it. "
        "Set TAVILY_API_KEY in .env to pull real context."
    )

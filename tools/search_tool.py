"""
tools/search_tool.py
====================
Web search tool using Tavily Search API.
Used by: Research Agent
"""

import os
from crewai.tools import tool
from fallback.fallback_handler import with_fallback


@tool("Web Search Tool")
def web_search_tool(query: str) -> str:
    """
    Search the web for information about a given query using Tavily Search API.

    Args:
        query: The search query string.

    Returns:
        A string containing search results or an error/fallback message.
    """
    return _search_with_fallback(query)


def _tavily_search(query: str) -> str:
    """Primary search using Tavily API."""
    import requests

    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        raise ValueError("TAVILY_API_KEY not set in environment.")

    url = "https://api.tavily.com/search"
    payload = {
        "api_key": api_key,
        "query": query,
        "search_depth": "advanced",
        "max_results": 5,
        "include_answer": True,
    }

    resp = requests.post(url, json=payload, timeout=15)
    resp.raise_for_status()
    data = resp.json()

    parts = []
    if data.get("answer"):
        parts.append(f"Summary: {data['answer']}\n")

    for i, r in enumerate(data.get("results", [])[:4], 1):
        title   = r.get("title", "")
        content = r.get("content", "")[:400]
        url_    = r.get("url", "")
        parts.append(f"[{i}] {title}\n{content}\nSource: {url_}\n")

    return "\n".join(parts) if parts else "No results found."


def _duckduckgo_fallback(query: str) -> str:
    """Fallback search using DuckDuckGo (no API key required)."""
    try:
        from duckduckgo_search import DDGS
        results = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=4):
                results.append(f"[Fallback] {r['title']}\n{r['body']}\nSource: {r['href']}\n")
        return "\n".join(results) if results else "No fallback results found."
    except Exception as e:
        return f"Both primary and fallback search failed. Last error: {e}"


def _search_with_fallback(query: str) -> str:
    """Try Tavily first; fall back to DuckDuckGo on failure."""
    try:
        return _tavily_search(query)
    except Exception as primary_error:
        print(f"[FALLBACK] Tavily search failed: {primary_error}. Trying DuckDuckGo...")
        return _duckduckgo_fallback(query)

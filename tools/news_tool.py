"""
tools/news_tool.py
==================
News fetching tool using NewsAPI.
Used by: Research Agent
"""

import os
import requests
from datetime import datetime, timedelta
from crewai.tools import tool


@tool("News Fetch Tool")
def news_fetch_tool(company_or_topic: str) -> str:
    """
    Fetch recent news articles about a company or topic using NewsAPI.

    Args:
        company_or_topic: The company name or topic to search news for.

    Returns:
        A formatted string of recent news headlines and summaries.
    """
    return _fetch_news_with_fallback(company_or_topic)


def _fetch_from_newsapi(query: str) -> str:
    """Primary: fetch from NewsAPI."""
    api_key = os.getenv("NEWSAPI_KEY")
    if not api_key:
        raise ValueError("NEWSAPI_KEY not set in environment.")

    from_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
    url = "https://newsapi.org/v2/everything"
    params = {
        "q": query,
        "from": from_date,
        "sortBy": "relevancy",
        "pageSize": 5,
        "apiKey": api_key,
        "language": "en",
    }

    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    articles = data.get("articles", [])
    if not articles:
        return f"No recent news found for '{query}'."

    lines = [f"Recent News for '{query}' (last 30 days):\n"]
    for i, a in enumerate(articles[:5], 1):
        title       = a.get("title", "N/A")
        description = a.get("description", "")[:200] or "No description."
        source      = a.get("source", {}).get("name", "Unknown")
        published   = a.get("publishedAt", "")[:10]
        lines.append(f"[{i}] {title}\n    {description}\n    Source: {source} | Date: {published}\n")

    return "\n".join(lines)


def _fetch_from_tavily_news(query: str) -> str:
    """Fallback: use Tavily with news topic filter."""
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return f"[Fallback unavailable] No news API keys configured for '{query}'."

    url = "https://api.tavily.com/search"
    payload = {
        "api_key": api_key,
        "query": f"{query} news 2024 2025",
        "search_depth": "basic",
        "max_results": 5,
        "topic": "news",
    }

    try:
        resp = requests.post(url, json=payload, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        results = data.get("results", [])
        if not results:
            return f"No news fallback results for '{query}'."

        lines = [f"[Fallback News via Tavily] Recent news for '{query}':\n"]
        for i, r in enumerate(results[:5], 1):
            lines.append(f"[{i}] {r.get('title', '')}\n    {r.get('content', '')[:200]}\n")
        return "\n".join(lines)
    except Exception as e:
        return f"All news sources failed for '{query}'. Error: {e}"


def _fetch_news_with_fallback(query: str) -> str:
    """Try NewsAPI first; fall back to Tavily news on failure."""
    try:
        return _fetch_from_newsapi(query)
    except Exception as e:
        print(f"[FALLBACK] NewsAPI failed: {e}. Trying Tavily news...")
        return _fetch_from_tavily_news(query)

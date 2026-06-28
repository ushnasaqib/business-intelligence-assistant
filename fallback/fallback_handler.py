"""
fallback/fallback_handler.py
============================
Centralized fallback and resilience logic for the BI Assistant.
"""

import os
import time
import functools
from typing import Callable, Any

# Simple in-memory cache
_tool_cache: dict = {}


def safe_llm():
    """
    Returns the best available LLM model name string for CrewAI.
    Tries primary model first, falls back to secondary.
    """
    primary_model  = os.getenv("PRIMARY_MODEL",  "gpt-4o-mini")
    fallback_model = os.getenv("FALLBACK_MODEL", "gpt-3.5-turbo")

    try:
        from openai import OpenAI
        client = OpenAI()
        client.models.retrieve(primary_model)
        print(f"[LLM] Using primary model: {primary_model}")
        return primary_model
    except Exception as e:
        print(f"[LLM FALLBACK] Primary model failed: {e}. Using: {fallback_model}")
        return fallback_model


def with_fallback(
    fallback_fn: Callable = None,
    retries: int = 2,
    delay: float = 1.5,
    use_cache: bool = True,
):
    """
    Decorator that adds retry logic, caching, and fallback to any tool function.
    """
    def decorator(fn: Callable) -> Callable:
        @functools.wraps(fn)
        def wrapper(*args, **kwargs) -> Any:
            cache_key = str(args) + str(sorted(kwargs.items()))

            if use_cache and cache_key in _tool_cache:
                print(f"[CACHE HIT] Returning cached result for: {args[0] if args else ''}")
                return _tool_cache[cache_key]

            last_error = None
            for attempt in range(1, retries + 1):
                try:
                    result = fn(*args, **kwargs)
                    if use_cache:
                        _tool_cache[cache_key] = result
                    return result
                except Exception as e:
                    last_error = e
                    print(f"[RETRY {attempt}/{retries}] {fn.__name__} failed: {e}")
                    if attempt < retries:
                        time.sleep(delay)

            if fallback_fn:
                print(f"[FALLBACK] All retries failed. Calling fallback for {fn.__name__}.")
                try:
                    result = fallback_fn(*args, **kwargs)
                    if use_cache:
                        _tool_cache[cache_key] = result
                    return result
                except Exception as fe:
                    print(f"[FALLBACK FAILED] {fe}")

            return (
                f"[ERROR] Tool '{fn.__name__}' failed after {retries} retries. "
                f"Last error: {last_error}."
            )

        return wrapper
    return decorator


def validate_report(report_text: str) -> dict:
    """
    Validate that a BI report meets minimum quality requirements.
    """
    required_sections = [
        "executive summary",
        "key findings",
        "recommendations",
        "conclusion",
    ]

    issues = []
    score  = 100

    if not report_text or len(report_text.strip()) < 200:
        return {"valid": False, "issues": ["Report is too short or empty."], "score": 0}

    report_lower = report_text.lower()

    for section in required_sections:
        if section not in report_lower:
            issues.append(f"Missing section: '{section.title()}'")
            score -= 20

    if len(report_text.split()) < 150:
        issues.append("Report has fewer than 150 words.")
        score -= 10

    return {
        "valid": score >= 60,
        "issues": issues,
        "score": max(score, 0),
    }


def graceful_error(context: str, error: Exception) -> str:
    """
    Return a user-friendly error message instead of crashing.
    """
    return (
        f"⚠️  An error occurred during '{context}'.\n"
        f"   Error type : {type(error).__name__}\n"
        f"   Message    : {str(error)}\n"
        "   The system will attempt to continue with available information."
    )
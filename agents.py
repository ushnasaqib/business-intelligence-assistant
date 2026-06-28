"""
agents.py
=========
Defines the four CrewAI agents for the Business Intelligence Assistant.

Agent Roles:
  1. Research Agent   — gathers raw information from web + news
  2. Analysis Agent   — evaluates and structures findings
  3. Writer Agent     — produces a polished BI report
  4. Reviewer Agent   — validates quality and flags issues
"""

from crewai import Agent
from tools.search_tool import web_search_tool
from tools.news_tool import news_fetch_tool
from tools.custom_tool import summarize_tool
from fallback.fallback_handler import safe_llm


# ── 1. Research Agent ──────────────────────────────────────────────────────────
def create_research_agent() -> Agent:
    return Agent(
        role="Senior Business Research Analyst",
        goal=(
            "Gather comprehensive, up-to-date information about the given company "
            "or industry topic from web and news sources."
        ),
        backstory=(
            "You are a seasoned research analyst with 10+ years of experience in "
            "business intelligence. You are meticulous, objective, and always verify "
            "information from multiple sources before passing it forward."
        ),
        tools=[web_search_tool, news_fetch_tool],
        llm=safe_llm(),
        verbose=True,
        allow_delegation=False,
        max_iter=1,
    )


# ── 2. Analysis Agent ──────────────────────────────────────────────────────────
def create_analysis_agent() -> Agent:
    return Agent(
        role="Business Intelligence Analyst",
        goal=(
            "Analyse raw research data to extract key insights, trends, risks, "
            "and opportunities. Structure findings into clear analytical points."
        ),
        backstory=(
            "You are a data-driven BI analyst who transforms raw information into "
            "actionable intelligence. You look for patterns, contradictions, and "
            "strategic implications that others might miss."
        ),
        tools=[summarize_tool],
        llm=safe_llm(),
        verbose=True,
        allow_delegation=False,
        max_iter=1,
    )


# ── 3. Writer Agent ────────────────────────────────────────────────────────────
def create_writer_agent() -> Agent:
    return Agent(
        role="BI Report Writer",
        goal=(
            "Transform analytical insights into a professional, well-structured "
            "Business Intelligence report suitable for executive review."
        ),
        backstory=(
            "You are a professional business writer with expertise in creating "
            "executive-level reports. Your reports are clear, concise, and always "
            "include an executive summary, key findings, and recommendations."
        ),
        tools=[],
        llm=safe_llm(),
        verbose=True,
        allow_delegation=False,
        max_iter=1,
    )


# ── 4. Reviewer Agent ──────────────────────────────────────────────────────────
def create_reviewer_agent() -> Agent:
    return Agent(
        role="Quality Assurance Reviewer",
        goal=(
            "Review the BI report for accuracy, completeness, logical consistency, "
            "and professional quality. Flag any issues and approve or request revision."
        ),
        backstory=(
            "You are a senior QA specialist who ensures every report meets the highest "
            "standards before it reaches the client. You check for factual consistency, "
            "logical flow, and actionable recommendations."
        ),
        tools=[],
        llm=safe_llm(),
        verbose=True,
        allow_delegation=False,
        max_iter=2,
    )

"""
tasks.py
========
Defines the four CrewAI tasks and maps them to agents.

Workflow (Sequential):
  Task 1: Research      → Research Agent
  Task 2: Analysis      → Analysis Agent   (uses Task 1 output)
  Task 3: Report        → Writer Agent     (uses Task 2 output)
  Task 4: Review        → Reviewer Agent   (uses Task 3 output)
"""

from crewai import Task
from agents import (
    create_research_agent,
    create_analysis_agent,
    create_writer_agent,
    create_reviewer_agent,
)


def create_tasks(topic: str):
    """
    Build and return all tasks for the given research topic.

    Args:
        topic: The company name or industry topic to research.

    Returns:
        (tasks_list, agents_list) — both in sequential order.
    """
    research_agent  = create_research_agent()
    analysis_agent  = create_analysis_agent()
    writer_agent    = create_writer_agent()
    reviewer_agent  = create_reviewer_agent()

    # ── Task 1: Research ───────────────────────────────────────────────────────
    research_task = Task(
        description=(
            f"Research the following topic thoroughly: '{topic}'.\n\n"
            "You must:\n"
            "1. Search the web for recent news and developments.\n"
            "2. Find key facts: market position, recent news, competitors, financials if available.\n"
            "3. Identify major trends or events in the last 6 months.\n"
            "4. Compile all findings into a structured raw research document.\n\n"
            "Do NOT analyse or interpret yet — just gather and organise facts\n"
        ),
        expected_output=(
            "A structured raw research document with sections: "
            "Overview, Recent News, Key Facts, Market Context, Sources."
        ),
        agent=research_agent,
    )

    # ── Task 2: Analysis ───────────────────────────────────────────────────────
    analysis_task = Task(
        description=(
            f"Analyse the research gathered about '{topic}'.\n\n"
            "You must:\n"
            "1. Identify the top 3-5 strategic insights.\n"
            "2. Highlight key risks and opportunities.\n"
            "3. Spot any trends or patterns in the data.\n"
            "4. Assess the competitive landscape.\n"
            "5. Use the summarize tool to condense key points.\n\n"
            "Base your analysis strictly on the research provided."
        ),
        expected_output=(
            "A structured analysis document with sections: "
            "Key Insights, Risks, Opportunities, Trends, Competitive Analysis."
        ),
        agent=analysis_agent,
        context=[research_task],
    )

    # ── Task 3: Report Writing ─────────────────────────────────────────────────
    report_task = Task(
        description=(
            f"Write a professional Business Intelligence report on '{topic}' "
            "using the research and analysis provided.\n\n"
            "The report must include:\n"
            "1. Executive Summary (3-4 sentences)\n"
            "2. Company/Topic Overview\n"
            "3. Key Findings (bullet points)\n"
            "4. Strategic Analysis (risks + opportunities)\n"
            "5. Recommendations (at least 3 actionable items)\n"
            "6. Conclusion\n\n"
            "Write in a professional tone suitable for executive review. "
            "Use markdown formatting."
        ),
        expected_output=(
            "A complete, professionally formatted Business Intelligence report "
            "in markdown with all required sections."
        ),
        agent=writer_agent,
        context=[research_task, analysis_task],
        output_file="outputs/bi_report.md",
    )

    # ── Task 4: Review ─────────────────────────────────────────────────────────
    review_task = Task(
        description=(
            "Review the Business Intelligence report produced by the Writer Agent.\n\n"
            "Check for:\n"
            "1. Factual consistency with the research and analysis.\n"
            "2. Completeness — are all required sections present?\n"
            "3. Logical flow and coherence.\n"
            "4. Actionability of recommendations.\n"
            "5. Professional tone and formatting.\n\n"
            "If the report passes, output: 'APPROVED: [brief reason]'.\n"
            "If it needs revision, output: 'REVISION NEEDED: [specific issues]'."
        ),
        expected_output=(
            "Either 'APPROVED: ...' with a brief quality summary, "
            "or 'REVISION NEEDED: ...' listing specific issues to fix."
        ),
        agent=reviewer_agent,
        context=[research_task, analysis_task, report_task],
    )

    tasks  = [research_task, analysis_task, report_task, review_task]
    agents = [research_agent, analysis_agent, writer_agent, reviewer_agent]

    return tasks, agents

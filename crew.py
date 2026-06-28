"""
crew.py
=======
Assembles and runs the CrewAI workflow for the BI Assistant.

Process: Sequential
  Research Agent → Analysis Agent → Writer Agent → Reviewer Agent

Usage:
    from crew import run_bi_crew
    result = run_bi_crew("Apple Inc")
"""

import os
from crewai import Crew, Process
from tasks import create_tasks
from fallback.fallback_handler import validate_report, graceful_error
from monitoring.langfuse_config import BIAssistantTracer


def run_bi_crew(topic: str) -> dict:
    """
    Run the full Business Intelligence CrewAI workflow for a given topic.

    Args:
        topic: Company name or industry topic to research.

    Returns:
        dict with keys: report (str), review (str), validation (dict), trace_url (str)
    """
    print(f"\n{'='*60}")
    print(f"  BI Assistant — Researching: {topic}")
    print(f"{'='*60}\n")

    # ── Initialize observability ───────────────────────────────────────────────
    tracer = BIAssistantTracer(topic=topic)

    try:
        # ── Build tasks and agents ─────────────────────────────────────────────
        tasks, agents = create_tasks(topic)

        # ── Assemble the Crew ──────────────────────────────────────────────────
        crew = Crew(
            agents=agents,
            tasks=tasks,
            process=Process.sequential,   # Tasks run one after another
            verbose=True,
            memory=False,                 # Stateless for simplicity
            max_rpm=30,                   # Rate limit: 30 requests/min
        )

        # ── Log agent starts ───────────────────────────────────────────────────
        agent_names = ["Research Agent", "Analysis Agent", "Writer Agent", "Reviewer Agent"]
        for name, task in zip(agent_names, tasks):
            tracer.log_agent_start(name, task.description)

        # ── Execute the crew ───────────────────────────────────────────────────
        print("[Crew] Starting sequential workflow...\n")
        result = crew.kickoff(inputs={"topic": topic})

        # ── Extract outputs ────────────────────────────────────────────────────
        # CrewAI returns a CrewOutput object; get string representation
        result_str = str(result)

        # Try to read the saved report file
        report_text = ""
        report_path = "outputs/bi_report.md"
        if os.path.exists(report_path):
            with open(report_path, "r", encoding="utf-8") as f:
                report_text = f.read()
        else:
            report_text = result_str

        # ── Log agent completions ──────────────────────────────────────────────
        for name in agent_names:
            tracer.log_agent_end(name, report_text[:200], status="success")

        # ── Validate output quality ────────────────────────────────────────────
        validation = validate_report(report_text)
        print(f"\n[Validation] Score: {validation['score']}/100")
        if validation["issues"]:
            print(f"[Validation] Issues: {', '.join(validation['issues'])}")
            tracer.log_fallback_event(
                "output_validation",
                f"Report score: {validation['score']}/100",
                f"Issues found: {validation['issues']}",
            )

        # ── Finalize trace ─────────────────────────────────────────────────────
        tracer.finalize(report_text, validation)

        return {
            "report"    : report_text,
            "review"    : result_str,
            "validation": validation,
            "topic"     : topic,
        }

    except Exception as e:
        error_msg = graceful_error("CrewAI workflow execution", e)
        print(error_msg)
        tracer.log_fallback_event("crew_execution_error", str(e), "Returning error message to user")
        tracer.finalize(error_msg, {"valid": False, "score": 0, "issues": [str(e)]})
        return {
            "report"    : error_msg,
            "review"    : "Workflow failed.",
            "validation": {"valid": False, "score": 0, "issues": [str(e)]},
            "topic"     : topic,
        }

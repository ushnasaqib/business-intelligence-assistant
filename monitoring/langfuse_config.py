"""
monitoring/langfuse_config.py
==============================
Langfuse observability setup for the BI Assistant.

Tracks:
  - Agent execution traces
  - LLM calls (model, tokens, latency)
  - Tool calls (name, input, output)
  - Errors and fallback events
  - Full run cost estimation
"""

import os
import time
from datetime import datetime
from typing import Optional


def get_langfuse_client():
    """
    Initialize and return a Langfuse client.
    Falls back gracefully if Langfuse keys are not set.

    Returns:
        Langfuse client object, or None if unavailable.
    """
    try:
        from langfuse import Langfuse

        client = Langfuse(
            public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
            secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
            host=os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com"),
        )
        print("[Langfuse] ✅ Observability enabled.")
        return client
    except ImportError:
        print("[Langfuse] ⚠️  langfuse package not installed. Run: pip install langfuse")
        return None
    except Exception as e:
        print(f"[Langfuse] ⚠️  Could not connect: {e}. Continuing without observability.")
        return None


class BIAssistantTracer:
    """
    Wraps Langfuse tracing for the BI Assistant workflow.
    Provides a simple interface to log traces, spans, and events.
    """

    def __init__(self, topic: str):
        self.topic     = topic
        self.client    = get_langfuse_client()
        self.trace     = None
        self.run_start = time.time()
        self._spans    = {}

        if self.client:
            self.trace = self.client.trace(
            name="bi-assistant-run",
            )
            print(f"[Langfuse] Trace created for topic: '{topic}'")

    def log_agent_start(self, agent_name: str, task_description: str):
        """Log the start of an agent's task execution."""
        if not self.trace:
            return
        span = self.trace.span(
            name=f"agent:{agent_name}",
            input={"task": task_description[:200]},
            metadata={"agent": agent_name},
        )
        self._spans[agent_name] = {"span": span, "start": time.time()}
        print(f"[Langfuse] Agent started: {agent_name}")

    def log_agent_end(self, agent_name: str, output: str, status: str = "success"):
        """Log the completion of an agent's task."""
        if not self.trace or agent_name not in self._spans:
            return
        entry    = self._spans[agent_name]
        duration = time.time() - entry["start"]
        entry["span"].end(
            output={"result": output[:500]},
            metadata={
                "status"          : status,
                "duration_seconds": round(duration, 2),
                "output_length"   : len(output),
            },
        )
        print(f"[Langfuse] Agent finished: {agent_name} ({duration:.1f}s, status={status})")

    def log_tool_call(self, tool_name: str, input_data: str, output_data: str, success: bool = True):
        """Log a tool call with input/output."""
        if not self.trace:
            return
        self.trace.span(
            name=f"tool:{tool_name}",
            input={"query": input_data[:200]},
            output={"result": output_data[:300]},
            metadata={
                "tool"   : tool_name,
                "success": success,
            },
        ).end()
        print(f"[Langfuse] Tool called: {tool_name} (success={success})")

    def log_fallback_event(self, event_type: str, reason: str, action_taken: str):
        """Log a fallback or error recovery event."""
        if not self.trace:
            return
        self.trace.event(
            name="fallback_triggered",
            input={"event_type": event_type, "reason": reason},
            output={"action": action_taken},
            level="WARNING",
        )
        print(f"[Langfuse] ⚠️ Fallback event: {event_type} — {action_taken}")

    def log_llm_call(self, model: str, prompt_tokens: int, completion_tokens: int, latency_ms: float):
        """Log an LLM call with token usage and cost estimate."""
        # Approximate cost (GPT-4o-mini pricing)
        cost_per_1k_input  = 0.00015
        cost_per_1k_output = 0.00060
        estimated_cost = (
            (prompt_tokens / 1000) * cost_per_1k_input +
            (completion_tokens / 1000) * cost_per_1k_output
        )

        if not self.trace:
            return
        self.trace.generation(
            name="llm-call",
            model=model,
            usage={
                "prompt_tokens"    : prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens"     : prompt_tokens + completion_tokens,
            },
            metadata={
                "latency_ms"     : round(latency_ms, 1),
                "estimated_cost_usd": round(estimated_cost, 6),
            },
        ).end()

    def finalize(self, final_output: str, validation_result: dict):
        """Close the trace with final output and validation score."""
        total_time = time.time() - self.run_start
        if not self.trace:
            print(f"[Local Log] Run completed in {total_time:.1f}s")
            return

        self.trace.update(
            output={
                "report_preview"    : final_output[:500],
                "validation_score"  : validation_result.get("score", 0),
                "validation_passed" : validation_result.get("valid", False),
                "issues"            : validation_result.get("issues", []),
            },
            metadata={
                "total_duration_seconds": round(total_time, 2),
                "topic": self.topic,
            },
        )
        if self.client:
            self.client.flush()
        print(f"[Langfuse] ✅ Trace finalized. Total time: {total_time:.1f}s")
        print(f"[Langfuse] 🔗 View traces at: https://cloud.langfuse.com")

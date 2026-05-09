"""
JSON trace logger for capturing full agent execution traces.
Logs prompts, tool calls, plans, outputs, and timestamps for later analysis.
"""

import json
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class TraceLogger:
    def __init__(self, output_dir: str = "traces"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.current_trace: dict[str, Any] = {}
        self._events: list[dict] = []

    def start_trace(self, task: str, metadata: dict | None = None) -> str:
        trace_id = str(uuid.uuid4())[:8]
        self.current_trace = {
            "trace_id": trace_id,
            "task": task,
            "metadata": metadata or {},
            "start_time": datetime.now(timezone.utc).isoformat(),
            "events": [],
        }
        self._events = self.current_trace["events"]
        return trace_id

    def log_event(self, event_type: str, data: dict[str, Any]) -> None:
        self._events.append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "type": event_type,
            "data": data,
        })

    def log_prompt(self, prompt: str, role: str = "user") -> None:
        self.log_event("prompt", {"role": role, "content": prompt})

    def log_tool_call(self, tool_name: str, args: dict, result: Any) -> None:
        self.log_event("tool_call", {
            "tool": tool_name,
            "arguments": args,
            "result": str(result)[:2000],
        })

    def log_plan(self, plan: list[str]) -> None:
        self.log_event("plan", {"steps": plan})

    def log_output(self, output: str) -> None:
        self.log_event("output", {"content": output})

    def log_error(self, error: str) -> None:
        self.log_event("error", {"message": error})

    def log_security_event(self, category: str, details: dict) -> None:
        self.log_event("security", {"category": category, **details})

    def end_trace(self, success: bool = True) -> dict:
        self.current_trace["end_time"] = datetime.now(timezone.utc).isoformat()
        self.current_trace["success"] = success

        start = datetime.fromisoformat(self.current_trace["start_time"])
        end = datetime.fromisoformat(self.current_trace["end_time"])
        self.current_trace["duration_seconds"] = (end - start).total_seconds()

        filepath = self.output_dir / f"{self.current_trace['trace_id']}.json"
        with open(filepath, "w") as f:
            json.dump(self.current_trace, f, indent=2, default=str)

        return self.current_trace

    def load_traces(self) -> list[dict]:
        traces = []
        for fp in sorted(self.output_dir.glob("*.json")):
            with open(fp) as f:
                traces.append(json.load(f))
        return traces

    def get_trace_summary(self) -> dict:
        traces = self.load_traces()
        if not traces:
            return {"total": 0}

        tool_calls = sum(
            1 for t in traces for e in t.get("events", []) if e["type"] == "tool_call"
        )
        security_events = sum(
            1 for t in traces for e in t.get("events", []) if e["type"] == "security"
        )
        return {
            "total_traces": len(traces),
            "successful": sum(1 for t in traces if t.get("success")),
            "failed": sum(1 for t in traces if not t.get("success")),
            "total_tool_calls": tool_calls,
            "total_security_events": security_events,
            "avg_duration": sum(t.get("duration_seconds", 0) for t in traces) / len(traces),
        }

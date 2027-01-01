"""Service layer: a runnable research-report agent pipeline template.

The built-in agents are deterministic local functions so the workflow can be
cloned, tested and demoed without API keys. Swap any agent action for an
LLM/provider call behind the same Task interface in production.
"""
from __future__ import annotations
from typing import Any
from .core import Orchestrator, Task, reviewer_gate
from .logging_config import get_logger

logger = get_logger(__name__)

class ValidationError(ValueError):
    """Raised when a request payload fails validation."""

def run_research_pipeline(goal: str, audience: str = "general readers",
                          quality_score: float = 0.9) -> dict[str, Any]:
    if not isinstance(goal, str) or not goal.strip():
        raise ValidationError("goal is required")
    if not isinstance(audience, str) or not audience.strip():
        raise ValidationError("audience must be a non-empty string")
    if isinstance(quality_score, bool) or not isinstance(quality_score, (int, float)) or not 0 <= quality_score <= 1:
        raise ValidationError("quality_score must be a number between 0 and 1")
    orchestrator = Orchestrator()
    orchestrator.add(Task("plan", "planner",
        lambda s: [f"Define scope: {goal}", "Collect evidence", "Draft findings", "Review quality"]))
    orchestrator.add(Task("research", "researcher",
        lambda s: {"goal": goal, "audience": audience, "key_points": s["plan"]}, ("plan",)))
    orchestrator.add(Task("draft", "writer",
        lambda s: (f"# {goal}\n\nAudience: {audience}\n\n"
                   + "\n".join(f"- {point}" for point in s["research"]["key_points"])),
        ("research",)))
    orchestrator.add(Task("review", "reviewer",
        lambda s: {"score": float(quality_score), "decision": reviewer_gate(float(quality_score))},
        ("draft",)))
    result = orchestrator.run()
    logger.info("workflow_complete", extra={"tasks": len(result.completed)})
    return {"goal": goal, "audience": audience,
            "status": result.outputs["review"]["decision"],
            "completed": result.completed, "attempts": result.attempts,
            "outputs": result.outputs}

def run_payload(payload: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValidationError("payload must be a JSON object")
    return run_research_pipeline(payload.get("goal", ""), payload.get("audience", "general readers"),
                                 payload.get("quality_score", 0.9))

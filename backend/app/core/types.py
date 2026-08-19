from typing import Any
from pydantic import BaseModel, Field


class Period(BaseModel):
    """Structured date period representation."""
    start_month: str  # YYYY-MM
    end_month: str    # YYYY-MM
    months: list[str]  # e.g., ["2026-05", "2026-06", "2026-07"]


class AgentTraceStep(BaseModel):
    """Structured agent trace step for developer visibility."""
    agent: str
    action: str
    tool: str | None = None
    input_args: dict[str, Any] | None = None
    output_summary: str | None = None
    execution_type: str = "deterministic"  # "llm" | "deterministic"
    model: str | None = None  # e.g., "openai/gpt-oss-120b", "duckdb_sql", "rule_engine", "template_engine"



class AgentState(BaseModel):
    """Structured agent execution state object."""
    request_id: str
    question: str
    intent: str | None = None
    period: Period | None = None
    selected_tools: list[str] = Field(default_factory=list)
    tool_results: dict[str, Any] = Field(default_factory=dict)
    investigation_results: dict[str, Any] | None = None
    final_answer: str | None = None
    agent_trace: list[AgentTraceStep] = Field(default_factory=list)

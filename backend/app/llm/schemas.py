"""Pydantic schemas for structured LLM inputs and outputs."""

from pydantic import BaseModel, Field


class OrchestratorPlan(BaseModel):
    """Structured plan returned by Orchestrator Agent."""
    intent: str = Field(description="Categorized intent, e.g. OVERALL_METRICS, STORE_RANKING, CHANNEL_PERFORMANCE, SKU_PERFORMANCE, CITY_TRENDS, WEEKEND_WEEKDAY, FESTIVE_PERFORMANCE, STORE_ROOT_CAUSE, UNSUPPORTED")
    selected_tools: list[str] = Field(description="List of registered tool names to execute")
    requires_investigation: bool = Field(default=False, description="True if question requires multi-step investigation agent")


class KeyTakeaway(BaseModel):
    """Individual business takeaway bullet point."""
    title: str
    text: str


class InsightSynthesis(BaseModel):
    """Structured business answer returned by Insight Synthesizer Agent."""
    headline: str = Field(description="Concise summary headline of the analysis result")
    answer: str = Field(description="Comprehensive business answer based strictly on tool data")
    key_takeaways: list[KeyTakeaway] = Field(default_factory=list, description="Key bullet point insights")

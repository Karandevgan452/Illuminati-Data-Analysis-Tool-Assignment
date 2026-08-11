"""FastAPI request and response schemas for chat and metadata endpoints."""

from typing import Any
from pydantic import BaseModel, Field
from app.core.types import AgentTraceStep


class ChatRequest(BaseModel):
    """Payload sent by frontend chat interface."""
    question: str = Field(..., min_length=1, max_length=1000, description="Natural language user question")


class ChatResponse(BaseModel):
    """Structured analytical response returned by POST /api/chat."""
    request_id: str
    question: str
    intent: str | None = None
    answer: str
    tool_results: dict[str, Any] = Field(default_factory=dict)
    agent_trace: list[AgentTraceStep] = Field(default_factory=list)


class HealthResponse(BaseModel):
    """Response payload for GET /api/health."""
    status: str
    environment: str


class MetadataResponse(BaseModel):
    """Response payload for GET /api/metadata."""
    dataset: str
    max_date: str
    last_3_months: str
    total_stores: int
    total_orders: int

"""FastAPI API routes for chat interaction and dataset analysis."""

from fastapi import APIRouter, HTTPException, status
from app.agents.orchestrator import OrchestratorAgent
from app.api.schemas import ChatRequest, ChatResponse
from app.core.errors import QuickBiteError

router = APIRouter(prefix="/api", tags=["Chat"])
orchestrator = OrchestratorAgent()


@router.post("/chat", response_model=ChatResponse)
def chat_endpoint(payload: ChatRequest) -> ChatResponse:
    """Primary chat endpoint executing agent workflow and returning structured analytical answer."""
    question = payload.question.strip()
    if not question:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Question cannot be empty.",
        )

    try:
        state = orchestrator.run(question=question)

        return ChatResponse(
            request_id=state.request_id,
            question=state.question,
            intent=state.intent,
            answer=state.final_answer or "No answer synthesized.",
            tool_results=state.tool_results,
            agent_trace=state.agent_trace,
        )
    except QuickBiteError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {e.message}",
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An internal error occurred while processing the request.",
        )

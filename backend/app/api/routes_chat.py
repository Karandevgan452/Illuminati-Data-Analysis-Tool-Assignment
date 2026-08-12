"""FastAPI API routes for chat interaction and dataset analysis."""

import structlog
from fastapi import APIRouter, HTTPException, status
from app.agents.orchestrator import OrchestratorAgent
from app.api.schemas import ChatRequest, ChatResponse
from app.core.errors import QuickBiteError

logger = structlog.get_logger(__name__)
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

    logger.info("api.chat_request_received", question=question)

    try:
        state = orchestrator.run(question=question)

        logger.info("api.chat_request_success", request_id=state.request_id, intent=state.intent)

        return ChatResponse(
            request_id=state.request_id,
            question=state.question,
            intent=state.intent,
            answer=state.final_answer or "No answer synthesized.",
            tool_results=state.tool_results,
            agent_trace=state.agent_trace,
        )
    except QuickBiteError as e:
        logger.error("api.chat_request_failed", error=e.message)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {e.message}",
        )
    except Exception as e:
        logger.error("api.chat_request_unexpected_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An internal error occurred while processing the request.",
        )

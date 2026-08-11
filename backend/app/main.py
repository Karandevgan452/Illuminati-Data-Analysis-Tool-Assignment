from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes_chat import router as chat_router
from app.api.schemas import HealthResponse, MetadataResponse
from app.core.config import settings
from app.observability.middleware import LoggingMiddleware
from app.observability.logging import setup_logging

# Initialize structured logging configuration
setup_logging()

app = FastAPI(
    title="QuickBite Agentic Analytics API",
    version="1.0.0",
    description="Agentic AI decision-support platform for QuickBite QSR analytics.",
)

# Add logging middleware first to trace all incoming requests
app.add_middleware(LoggingMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Router
app.include_router(chat_router)


@app.get("/api/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    """Basic health check endpoint."""
    return HealthResponse(status="ok", environment=settings.ENV)


@app.get("/api/metadata", response_model=MetadataResponse)
def metadata() -> MetadataResponse:
    """Dataset metadata and coverage information."""
    return MetadataResponse(
        dataset=settings.DATASET_PATH,
        max_date="2026-07-31",
        last_3_months="May 2026 - July 2026",
        total_stores=50,
        total_orders=20000,
    )

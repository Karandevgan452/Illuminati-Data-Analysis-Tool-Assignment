from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings

app = FastAPI(
    title="QuickBite Agentic Analytics API",
    version="1.0.0",
    description="Agentic AI decision-support platform for QuickBite QSR analytics.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check() -> dict[str, str]:
    """Basic health check endpoint."""
    return {"status": "ok", "environment": settings.ENV}


@app.get("/api/metadata")
def metadata() -> dict[str, str]:
    """Dataset metadata and coverage information."""
    return {
        "dataset": settings.DATASET_PATH,
        "max_date": "2026-07-31",
        "last_3_months": "May 2026 - July 2026",
    }

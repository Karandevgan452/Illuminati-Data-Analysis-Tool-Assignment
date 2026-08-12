from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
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


# Frontend static build mounting (frontend/out)
def _get_frontend_out_dir() -> Path | None:
    root = Path(__file__).resolve().parent.parent.parent
    candidate = root / "frontend" / "out"
    if candidate.exists():
        return candidate
    candidate_parent = root.parent / "frontend" / "out"
    if candidate_parent.exists():
        return candidate_parent
    return None


frontend_out_dir = _get_frontend_out_dir()

if frontend_out_dir:
    _next_dir = frontend_out_dir / "_next"
    if _next_dir.exists():
        app.mount("/_next", StaticFiles(directory=str(_next_dir)), name="next_static")

    @app.get("/{full_path:path}")
    def serve_frontend(full_path: str):
        target_file = frontend_out_dir / full_path
        if full_path and target_file.is_file():
            return FileResponse(target_file)

        html_file = frontend_out_dir / f"{full_path}.html"
        if full_path and html_file.is_file():
            return FileResponse(html_file)

        index_file = frontend_out_dir / "index.html"
        if index_file.exists():
            return FileResponse(index_file)

        return {"detail": "Frontend static build not found"}


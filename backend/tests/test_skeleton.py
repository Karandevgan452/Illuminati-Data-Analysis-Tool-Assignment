from fastapi.testclient import TestClient
from app.main import app
from app.core.config import settings
from app.core.types import AgentState


def test_settings_loaded():
    """Verify default settings are loaded correctly."""
    assert settings.GROQ_MODEL in ["openai/gpt-oss-120b", "llama-3.3-70b-versatile"]
    assert settings.DATASET_PATH == "QSR_Agentic_Insights_Dataset.xlsx"



def test_agent_state_schema():
    """Verify AgentState model structure."""
    state = AgentState(
        request_id="req_001",
        question="What is total revenue?",
        selected_tools=["get_last_3_month_metrics"],
    )
    assert state.request_id == "req_001"
    assert state.question == "What is total revenue?"
    assert state.selected_tools == ["get_last_3_month_metrics"]


def test_health_check_endpoint():
    """Verify health check route returns status ok."""
    client = TestClient(app)
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


def test_metadata_endpoint():
    """Verify metadata endpoint returns dataset information."""
    client = TestClient(app)
    response = client.get("/api/metadata")
    assert response.status_code == 200
    data = response.json()
    assert data["max_date"] == "2026-07-31"

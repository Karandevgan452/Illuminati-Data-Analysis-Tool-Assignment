from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_endpoint():
    """Verify GET /api/health endpoint."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "environment" in data


def test_metadata_endpoint():
    """Verify GET /api/metadata endpoint."""
    response = client.get("/api/metadata")
    assert response.status_code == 200
    data = response.json()
    assert data["max_date"] == "2026-07-31"
    assert data["total_stores"] == 50
    assert data["total_orders"] == 20000


def test_chat_endpoint_q1():
    """Verify POST /api/chat for Q1 query."""
    payload = {"question": "What were the total revenue, orders, and average order value for the last 3 months?"}
    response = client.post("/api/chat", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert "request_id" in data
    assert data["intent"] == "OVERALL_METRICS"
    assert "get_last_3_month_metrics" in data["tool_results"]
    assert "3,356,930.68" in data["answer"] or "3,356,930" in data["answer"]
    assert len(data["agent_trace"]) > 0


def test_chat_endpoint_q2():
    """Verify POST /api/chat for Q2 query."""
    payload = {"question": "Which are the top 5 and bottom 5 stores by revenue?"}
    response = client.post("/api/chat", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert data["intent"] == "STORE_RANKING"
    assert "get_store_rankings" in data["tool_results"]
    assert "ST004" in data["answer"]
    assert "ST019" in data["answer"]


def test_chat_endpoint_q8():
    """Verify POST /api/chat for Q8 query."""
    payload = {"question": "Which stores have consistently declined in the last 3 months, and what are the key reasons?"}
    response = client.post("/api/chat", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert data["intent"] == "STORE_ROOT_CAUSE"
    assert "find_consistently_declining_stores" in data["tool_results"]
    assert "ST039" in data["answer"]


def test_chat_endpoint_empty_question():
    """Verify POST /api/chat returns 400 Bad Request on empty question."""
    payload = {"question": "   "}
    response = client.post("/api/chat", json=payload)
    assert response.status_code == 400
    data = response.json()
    assert "Question cannot be empty" in data["detail"]

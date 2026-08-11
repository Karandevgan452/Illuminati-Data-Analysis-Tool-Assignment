import json
from fastapi.testclient import TestClient
from app.main import app
from app.observability.context import set_request_context, get_request_context
from app.observability.logging import mask_sensitive_data, get_logger

client = TestClient(app)


def test_context_var_management():
    """Verify request context variables can be set and retrieved."""
    set_request_context(request_id="req_test_123", agent_run_id="run_456")
    ctx = get_request_context()

    assert ctx["request_id"] == "req_test_123"
    assert ctx["agent_run_id"] == "run_456"


def test_logging_middleware_tracing():
    """Verify LoggingMiddleware injects X-Request-ID header into API responses."""
    response = client.get("/api/health")
    assert response.status_code == 200
    assert "X-Request-ID" in response.headers
    assert response.headers["X-Request-ID"].startswith("req_")


def test_custom_x_request_id_header():
    """Verify custom X-Request-ID header is preserved."""
    response = client.get("/api/health", headers={"X-Request-ID": "custom_req_999"})
    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "custom_req_999"


def test_sensitive_data_masking():
    """Verify API keys are masked in log dictionaries."""
    sample_event = {
        "event": "llm.request",
        "api_key": "gsk_secret_key_12345",
        "prompt": "Test prompt",
    }
    sanitized = mask_sensitive_data(None, "info", sample_event)
    assert sanitized["api_key"] == "[REDACTED_API_KEY]"

"""Global Pytest configuration and fixtures guaranteeing zero live LLM API calls during tests."""

import os
import pytest
from app.core.config import settings
import app.llm.groq_client as groq_module


@pytest.fixture(autouse=True)
def force_dummy_groq_api_key(monkeypatch):
    """Guarantees that all pytest runs use offline deterministic mock LLM mode to prevent consuming live API rate limits."""
    dummy_key = "gsk_dummy_pytest_key_placeholder"
    monkeypatch.setenv("GROQ_API_KEY", dummy_key)
    settings.GROQ_API_KEY = dummy_key
    groq_module._groq_client_instance = None
    yield
    groq_module._groq_client_instance = None

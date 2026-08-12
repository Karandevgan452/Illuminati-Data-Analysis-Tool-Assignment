import pytest
from app.core.errors import LLMExecutionError
from app.llm.groq_client import GroqClient, get_groq_client
from app.llm.prompts import ORCHESTRATOR_SYSTEM_PROMPT, INVESTIGATION_SYSTEM_PROMPT, INSIGHT_SYSTEM_PROMPT
from app.llm.schemas import OrchestratorPlan, InsightSynthesis, KeyTakeaway


def test_groq_client_mock_completion_intent_planning():
    """Verify GroqClient mock completion returns structured tool plans."""
    client = get_groq_client()

    # Question 1: Total revenue
    res1 = client.generate_json(
        "What were the total revenue and orders for the last 3 months?",
        system_prompt=ORCHESTRATOR_SYSTEM_PROMPT,
    )
    plan1 = OrchestratorPlan.model_validate(res1)
    assert plan1.intent == "OVERALL_METRICS"
    assert "get_last_3_month_metrics" in plan1.selected_tools

    # Question 2: Top stores
    res2 = client.generate_json(
        "Which are the top 5 and bottom 5 stores by revenue?",
        system_prompt=ORCHESTRATOR_SYSTEM_PROMPT,
    )
    plan2 = OrchestratorPlan.model_validate(res2)
    assert plan2.intent == "STORE_RANKING"
    assert "get_store_rankings" in plan2.selected_tools

    # Question 8: Declining stores
    res8 = client.generate_json(
        "Which stores have consistently declined in the last 3 months and why?",
        system_prompt=ORCHESTRATOR_SYSTEM_PROMPT,
    )
    plan8 = OrchestratorPlan.model_validate(res8)
    assert plan8.intent == "STORE_ROOT_CAUSE"
    assert "find_consistently_declining_stores" in plan8.selected_tools
    assert plan8.requires_investigation is True


def test_schemas_instantiation():
    """Verify Pydantic schemas validate structured inputs."""
    plan = OrchestratorPlan(
        intent="STORE_RANKING",
        selected_tools=["get_store_rankings"],
        requires_investigation=False,
    )
    assert plan.intent == "STORE_RANKING"
    assert plan.selected_tools == ["get_store_rankings"]

    insight = InsightSynthesis(
        headline="Top 5 stores identified",
        answer="The top 5 stores by revenue are ST004, ST034, ST022, ST027, ST041.",
        key_takeaways=[
            KeyTakeaway(title="Top Store", text="ST004 leads with 396k revenue.")
        ],
    )
    assert insight.headline == "Top 5 stores identified"
    assert len(insight.key_takeaways) == 1


def test_system_prompts_contain_rules():
    """Verify system prompts contain strict operational constraints."""
    assert "Do NOT perform calculations yourself" in ORCHESTRATOR_SYSTEM_PROMPT
    assert "find_consistently_declining_stores" in ORCHESTRATOR_SYSTEM_PROMPT

    assert "Ground all observations strictly in tool data" in INVESTIGATION_SYSTEM_PROMPT
    assert "Distinguish correlation from causality" in INVESTIGATION_SYSTEM_PROMPT

    assert "NEVER invent numbers or alter numerical claims" in INSIGHT_SYSTEM_PROMPT


def test_invalid_json_handling():
    """Verify LLMExecutionError is raised on malformed JSON response."""
    client = GroqClient(api_key="gsk_dummy_test")
    # Simulate bad JSON parsing by monkeypatching generate_completion
    client.generate_completion = lambda *args, **kwargs: "INVALID JSON {{"
    with pytest.raises(LLMExecutionError):
        client.generate_json("test prompt")

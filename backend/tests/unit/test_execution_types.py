"""Unit tests verifying LLM call vs Deterministic layer execution differentiation and trace tags."""

import pytest
from unittest.mock import MagicMock
from app.agents.orchestrator import OrchestratorAgent
from app.agents.insight import InsightAgent
from app.agents.investigation import InvestigationAgent
from app.core.types import AgentState
from app.llm.groq_client import GroqClient


def test_deterministic_trace_layer_tagging():
    """Verify that offline/deterministic mode explicitly tags every layer as deterministic."""
    # Using dummy client triggers deterministic mode across all layers
    dummy_client = GroqClient(api_key="gsk_dummy_offline_test")
    agent = OrchestratorAgent(llm_client=dummy_client)

    state = agent.run("What were the total revenue and orders for the last 3 months?")

    assert len(state.agent_trace) >= 4
    for step in state.agent_trace:
        assert step.execution_type is not None
        assert step.execution_type in ["deterministic", "llm"]

    # Layer 1: Planning step
    plan_steps = [s for s in state.agent_trace if s.action == "plan_created"]
    assert len(plan_steps) == 1
    assert plan_steps[0].execution_type == "deterministic"
    assert plan_steps[0].model == "rule_based_fallback"

    # Layer 2: Tool Execution step
    tool_steps = [s for s in state.agent_trace if s.action == "execute_tool"]
    assert len(tool_steps) >= 1
    for t_step in tool_steps:
        assert t_step.execution_type == "deterministic"
        assert t_step.model == "duckdb_sql"

    # Layer 4: Insight Synthesis step
    insight_steps = [s for s in state.agent_trace if s.agent == "insight_agent" and s.action == "complete_insight"]
    assert len(insight_steps) == 1
    assert insight_steps[0].execution_type == "deterministic"
    assert insight_steps[0].model == "deterministic_template"


def test_llm_trace_layer_tagging():
    """Verify that when an LLM call occurs, Layer 1 and Layer 4 are tagged as LLM while analytics remain deterministic."""
    mock_llm = MagicMock(spec=GroqClient)
    mock_llm._is_dummy = False
    mock_llm.client = MagicMock()
    mock_llm.model = "mock-groq-model-v1"

    # Mock structured JSON outputs from LLM
    def mock_generate_json(prompt, system_prompt=None, temperature=0.0):
        if "Orchestrator Agent" in (system_prompt or ""):
            return {
                "intent": "STORE_RANKING",
                "selected_tools": ["get_store_rankings"],
                "requires_investigation": False,
            }
        else:
            return {
                "headline": "Top Stores LLM Analysis",
                "answer": "Stores ST004 and ST034 generated the highest net revenue.",
                "key_takeaways": [
                    {"title": "Leader", "text": "ST004 led performance."}
                ],
            }

    mock_llm.generate_json.side_effect = mock_generate_json

    agent = OrchestratorAgent(llm_client=mock_llm)
    state = agent.run("Which are the top 5 and bottom 5 stores by revenue?")

    # Layer 1: Planning step must be tagged LLM
    plan_steps = [s for s in state.agent_trace if s.action == "plan_created"]
    assert len(plan_steps) == 1
    assert plan_steps[0].execution_type == "llm"
    assert plan_steps[0].model == "mock-groq-model-v1"

    # Layer 2: Tool Execution must remain deterministic DuckDB SQL
    tool_steps = [s for s in state.agent_trace if s.action == "execute_tool"]
    assert len(tool_steps) >= 1
    for t_step in tool_steps:
        assert t_step.execution_type == "deterministic"
        assert t_step.model == "duckdb_sql"

    # Layer 4: Final Insight Synthesis must be tagged LLM
    insight_steps = [s for s in state.agent_trace if s.agent == "insight_agent" and s.action == "complete_insight"]
    assert len(insight_steps) == 1
    assert insight_steps[0].execution_type == "llm"
    assert insight_steps[0].model == "mock-groq-model-v1"


def test_investigation_layer_deterministic_tagging():
    """Verify that multi-step deep dive investigation (Layer 3) is tagged as deterministic DuckDB execution."""
    inv_agent = InvestigationAgent()
    state = AgentState(request_id="test_req", question="Consistently declining stores")
    updated_state = inv_agent.run(state)

    inv_complete_steps = [s for s in updated_state.agent_trace if s.action == "complete_investigation"]
    assert len(inv_complete_steps) == 1
    assert inv_complete_steps[0].execution_type == "deterministic"
    assert inv_complete_steps[0].model == "duckdb_sql"

import pytest
from app.agents.orchestrator import OrchestratorAgent
from app.agents.investigation import InvestigationAgent
from app.agents.insight import InsightAgent
from app.core.types import AgentState


def test_orchestrator_q1_query():
    """Verify end-to-end agent orchestration for Q1 (overall 3-month metrics)."""
    agent = OrchestratorAgent()
    state = agent.run("What were the total revenue, orders, and average order value for the last 3 months?")

    assert state.intent == "OVERALL_METRICS"
    assert "get_last_3_month_metrics" in state.selected_tools
    assert "get_last_3_month_metrics" in state.tool_results
    assert state.final_answer is not None
    assert "3,356,930.68" in state.final_answer or "3,356,930" in state.final_answer
    assert len(state.agent_trace) >= 4


def test_orchestrator_q2_query():
    """Verify end-to-end agent orchestration for Q2 (store rankings)."""
    agent = OrchestratorAgent()
    state = agent.run("Which are the top 5 and bottom 5 stores by revenue?")

    assert state.intent == "STORE_RANKING"
    assert "get_store_rankings" in state.selected_tools
    assert "get_store_rankings" in state.tool_results
    assert state.final_answer is not None
    assert "ST004" in state.final_answer
    assert "ST019" in state.final_answer


def test_orchestrator_q5_query():
    """Verify end-to-end agent orchestration for Q5 (city decline)."""
    agent = OrchestratorAgent()
    state = agent.run("Which cities have shown a decline in revenue over the last 3 months?")

    assert state.intent == "CITY_TRENDS"
    assert "get_city_revenue_trends" in state.selected_tools
    assert "get_city_revenue_trends" in state.tool_results
    assert state.final_answer is not None


def test_orchestrator_q8_query():
    """Verify end-to-end multi-agent investigation orchestration for Q8 (consistent store decline)."""
    agent = OrchestratorAgent()
    state = agent.run("Which stores have consistently declined in the last 3 months, and what are the key reasons?")

    assert state.intent == "STORE_ROOT_CAUSE"
    assert "find_consistently_declining_stores" in state.selected_tools
    assert state.investigation_results is not None
    assert state.investigation_results["total_declining_stores"] == 9
    assert "ST039" in state.investigation_results["store_drivers"]
    assert state.final_answer is not None
    assert "ST039" in state.final_answer


def test_investigation_agent_direct():
    """Verify direct InvestigationAgent execution."""
    inv_agent = InvestigationAgent()
    state = AgentState(request_id="test_inv", question="Q8 test")
    updated_state = inv_agent.run(state)

    assert updated_state.investigation_results is not None
    assert updated_state.investigation_results["total_declining_stores"] == 9
    assert len(updated_state.agent_trace) >= 2


def test_insight_agent_direct():
    """Verify direct InsightAgent execution."""
    ins_agent = InsightAgent()
    state = AgentState(
        request_id="test_ins",
        question="Q1 test",
        tool_results={
            "get_last_3_month_metrics": {
                "period_start": "2026-05",
                "period_end": "2026-07",
                "total_revenue": 3356930.68,
                "total_orders": 4930,
                "avg_order_value": 680.919,
                "monthly_breakdown": [],
            }
        },
    )
    updated_state = ins_agent.run(state)
    assert updated_state.final_answer is not None
    assert "3,356,930.68" in updated_state.final_answer

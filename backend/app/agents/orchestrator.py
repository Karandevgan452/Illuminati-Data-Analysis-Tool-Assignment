"""Orchestrator Agent routing user requests, selecting tools, and coordinating agent workflows."""

import uuid
import structlog
from app.analytics.duckdb_service import DuckDBService, get_duckdb_service
from app.core.types import AgentState, AgentTraceStep
from app.llm.groq_client import GroqClient, get_groq_client
from app.llm.prompts import ORCHESTRATOR_SYSTEM_PROMPT
from app.llm.schemas import OrchestratorPlan
from app.tools.registry import TOOL_REGISTRY, get_tool
from app.agents.investigation import InvestigationAgent
from app.agents.insight import InsightAgent

logger = structlog.get_logger(__name__)


class OrchestratorAgent:
    """Agent A: Primary entrypoint orchestrating intent classification, tool execution, investigation, and insight synthesis."""

    def __init__(self, db: DuckDBService | None = None, llm_client: GroqClient | None = None):
        self.db = db or get_duckdb_service()
        self.llm_client = llm_client or get_groq_client()
        self.investigation_agent = InvestigationAgent(self.db)
        self.insight_agent = InsightAgent(self.llm_client)

    def run(self, question: str, request_id: str | None = None) -> AgentState:
        """Processes a natural language query end-to-end through the agent workflow."""
        req_id = request_id or f"req_{uuid.uuid4().hex[:8]}"

        logger.info("orchestrator.received_query", question=question, request_id=req_id)

        state = AgentState(
            request_id=req_id,
            question=question,
        )

        state.agent_trace.append(
            AgentTraceStep(
                agent="orchestrator",
                action="start",
                execution_type="deterministic",
                model="orchestrator_core",
                output_summary=f"Received query: '{question}'",
            )
        )

        # Step 1: Create execution plan using LLM (or deterministic fallback)
        prompt = f"User Question: {question}"
        is_llm_plan = False
        model_used: str | None = None

        if not getattr(self.llm_client, "_is_dummy", False) and getattr(self.llm_client, "client", None) is not None:
            try:
                plan_dict = self.llm_client.generate_json(prompt, system_prompt=ORCHESTRATOR_SYSTEM_PROMPT)
                plan = OrchestratorPlan.model_validate(plan_dict)
                is_llm_plan = True
                model_used = getattr(self.llm_client, "model", "groq")
            except Exception as e:
                logger.warning("orchestrator.fallback_plan_used", error=str(e))
                plan = self._fallback_plan(question)
                model_used = "rule_based_fallback"
        else:
            plan = self._fallback_plan(question)
            model_used = "rule_based_fallback"

        state.intent = plan.intent
        state.selected_tools = [t for t in plan.selected_tools if t in TOOL_REGISTRY]

        logger.info(
            "orchestrator.plan_created",
            intent=state.intent,
            selected_tools=state.selected_tools,
            requires_investigation=plan.requires_investigation,
            execution_type="llm" if is_llm_plan else "deterministic",
            model=model_used,
        )

        state.agent_trace.append(
            AgentTraceStep(
                agent="orchestrator",
                action="plan_created",
                execution_type="llm" if is_llm_plan else "deterministic",
                model=model_used,
                output_summary=f"Plan ({'LLM: ' + str(model_used) if is_llm_plan else 'Deterministic Rule Engine'}): Intent={plan.intent}, Tools={state.selected_tools}, Investigation={plan.requires_investigation}",
            )
        )

        # Step 2: Execute selected analytical tools (Deterministic DuckDB SQL Layer)
        for tool_name in state.selected_tools:
            if tool_name == "analyze_store_drivers":
                continue  # Executed per store ID by InvestigationAgent

            logger.info("orchestrator.tool_execution_start", tool=tool_name)
            tool_fn = get_tool(tool_name)
            tool_res = tool_fn(db=self.db)

            # Store serializable tool result
            if hasattr(tool_res, "model_dump"):
                state.tool_results[tool_name] = tool_res.model_dump()
            else:
                state.tool_results[tool_name] = tool_res

            logger.info("orchestrator.tool_execution_completed", tool=tool_name)

            state.agent_trace.append(
                AgentTraceStep(
                    agent="orchestrator",
                    action="execute_tool",
                    tool=tool_name,
                    execution_type="deterministic",
                    model="duckdb_sql",
                    output_summary=f"Tool '{tool_name}' executed deterministically via DuckDB SQL",
                )
            )

        # Step 3: Trigger Investigation Agent if required or intent is root cause
        if plan.requires_investigation or plan.intent == "STORE_ROOT_CAUSE":
            logger.info("orchestrator.triggering_investigation")
            state = self.investigation_agent.run(state)

        # Step 4: Synthesize final answer using Insight Agent
        logger.info("orchestrator.triggering_insight_synthesis")
        state = self.insight_agent.run(state)

        state.agent_trace.append(
            AgentTraceStep(
                agent="orchestrator",
                action="complete",
                execution_type="deterministic",
                model="orchestrator_core",
                output_summary="Orchestration workflow completed successfully",
            )
        )

        logger.info("orchestrator.workflow_completed", request_id=req_id, intent=state.intent)

        return state

    def _fallback_plan(self, question: str) -> OrchestratorPlan:
        """Deterministic keyword-based intent resolution fallback."""
        q_lower = question.lower()

        if "consistently declined" in q_lower or "reasons" in q_lower:
            return OrchestratorPlan(
                intent="STORE_ROOT_CAUSE",
                selected_tools=["find_consistently_declining_stores"],
                requires_investigation=True,
            )
        elif "top 5 and bottom 5 stores" in q_lower or ("top 5" in q_lower and "store" in q_lower):
            return OrchestratorPlan(
                intent="STORE_RANKING",
                selected_tools=["get_store_rankings"],
                requires_investigation=False,
            )
        elif "city" in q_lower or "decline" in q_lower:
            return OrchestratorPlan(
                intent="CITY_TRENDS",
                selected_tools=["get_city_revenue_trends"],
                requires_investigation=False,
            )
        elif "channel" in q_lower or "swiggy" in q_lower or "zomato" in q_lower:
            return OrchestratorPlan(
                intent="CHANNEL_PERFORMANCE",
                selected_tools=["get_channel_performance"],
                requires_investigation=False,
            )
        elif "sku" in q_lower or "quantity" in q_lower:
            return OrchestratorPlan(
                intent="SKU_PERFORMANCE",
                selected_tools=["get_top_skus"],
                requires_investigation=False,
            )
        elif "weekend" in q_lower or "weekday" in q_lower:
            return OrchestratorPlan(
                intent="WEEKEND_WEEKDAY",
                selected_tools=["get_weekend_weekday_performance"],
                requires_investigation=False,
            )
        elif "festive" in q_lower or "diwali" in q_lower or "pujo" in q_lower:
            return OrchestratorPlan(
                intent="FESTIVE_PERFORMANCE",
                selected_tools=["get_festive_performance"],
                requires_investigation=False,
            )

        return OrchestratorPlan(
            intent="OVERALL_METRICS",
            selected_tools=["get_last_3_month_metrics"],
            requires_investigation=False,
        )

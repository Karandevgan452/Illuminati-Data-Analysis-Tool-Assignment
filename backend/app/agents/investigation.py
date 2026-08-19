"""Investigation Agent performing multi-step root-cause analysis across dimensions."""

from typing import Any
import structlog
from app.analytics.duckdb_service import DuckDBService, get_duckdb_service
from app.core.types import AgentState, AgentTraceStep
from app.tools.root_cause import find_consistently_declining_stores, analyze_store_drivers

logger = structlog.get_logger(__name__)


class InvestigationAgent:
    """Agent B: Conducts multi-step deep dive investigations over structured tool results."""

    def __init__(self, db: DuckDBService | None = None):
        self.db = db or get_duckdb_service()

    def run(self, state: AgentState) -> AgentState:
        """Executes multi-step investigation for store root cause questions (Q8)."""
        logger.info("investigation.started", request_id=state.request_id)

        trace_step = AgentTraceStep(
            agent="investigation_agent",
            action="start_investigation",
            execution_type="deterministic",
            model="investigation_core",
            output_summary="Beginning multi-dimensional driver analysis",
        )
        state.agent_trace.append(trace_step)

        # Step 1: Find declining stores if not present in tool results
        declining_data = state.tool_results.get("find_consistently_declining_stores")
        if not declining_data:
            logger.info("investigation.executing_find_declining_stores")
            res = find_consistently_declining_stores(self.db)
            declining_data = res.model_dump()
            state.tool_results["find_consistently_declining_stores"] = declining_data

        declining_stores = declining_data.get("declining_stores", [])
        investigation_summary: dict[str, Any] = {
            "total_declining_stores": len(declining_stores),
            "store_drivers": {},
        }

        # Step 2: For each declining store (or top 3 for brevity), analyze drivers
        target_stores = declining_stores[:3] if len(declining_stores) > 3 else declining_stores

        for s_info in target_stores:
            s_id = s_info["store_id"]
            logger.info("investigation.analyzing_store_drivers", store_id=s_id)
            driver_res = analyze_store_drivers(s_id, self.db)
            investigation_summary["store_drivers"][s_id] = driver_res.model_dump()

        state.investigation_results = investigation_summary

        state.agent_trace.append(
            AgentTraceStep(
                agent="investigation_agent",
                action="complete_investigation",
                execution_type="deterministic",
                model="duckdb_sql",
                output_summary=f"Investigated {len(target_stores)} declining stores deterministically via DuckDB multi-dimensional driver analysis",
            )
        )

        logger.info("investigation.completed", target_stores_count=len(target_stores))

        return state

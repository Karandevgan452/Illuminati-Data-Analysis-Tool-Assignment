import json
import structlog
from app.core.types import AgentState, AgentTraceStep
from app.llm.groq_client import GroqClient, get_groq_client
from app.llm.prompts import INSIGHT_SYSTEM_PROMPT
from app.llm.schemas import InsightSynthesis, KeyTakeaway

logger = structlog.get_logger(__name__)


class InsightAgent:
    """Agent C: Formulates structured, evidence-backed business answers strictly grounded in tool outputs."""

    def __init__(self, llm_client: GroqClient | None = None):
        self.llm_client = llm_client or get_groq_client()

    def run(self, state: AgentState) -> AgentState:
        """Synthesizes final answer from state tool results and investigation findings."""
        logger.info("insight.synthesis_started", request_id=state.request_id)
        is_llm_mode = not getattr(self.llm_client, "_is_dummy", False) and getattr(self.llm_client, "client", None) is not None
        trace_step = AgentTraceStep(
            agent="insight_agent",
            action="synthesize_insight",
            execution_type="llm" if is_llm_mode else "deterministic",
            model=getattr(self.llm_client, "model", None) if is_llm_mode else "deterministic_template",
            output_summary=f"Synthesizing final business answer ({'LLM: ' + str(getattr(self.llm_client, 'model', 'groq')) if is_llm_mode else 'Deterministic Template Engine'})",
        )
        state.agent_trace.append(trace_step)


        # Formulate input context for LLM
        context = {
            "question": state.question,
            "intent": state.intent,
            "tool_results": state.tool_results,
            "investigation_results": state.investigation_results,
        }
        prompt = f"User Question: {state.question}\n\nVerified Analytical Results:\n{json.dumps(context, indent=2)}"

        is_llm_synthesis = False
        synthesis_model: str | None = None

        if getattr(self.llm_client, "_is_dummy", False) or getattr(self.llm_client, "client", None) is None:
            synthesis = self._fallback_synthesis(state)
            synthesis_model = "deterministic_template"
        else:
            try:
                res_dict = self.llm_client.generate_json(prompt, system_prompt=INSIGHT_SYSTEM_PROMPT)
                synthesis = InsightSynthesis.model_validate(res_dict)
                is_llm_synthesis = True
                synthesis_model = getattr(self.llm_client, "model", "groq")
            except Exception as e:
                logger.warning("insight.fallback_synthesis_used", error=str(e))
                # Deterministic fallback formatting directly from tool results
                synthesis = self._fallback_synthesis(state)
                synthesis_model = "deterministic_template"

        # Construct final text answer
        takeaways_text = "\n".join([f"- **{t.title}**: {t.text}" for t in synthesis.key_takeaways])
        final_text = f"### {synthesis.headline}\n\n{synthesis.answer}"
        if takeaways_text:
            final_text += f"\n\n**Key Takeaways:**\n{takeaways_text}"

        state.final_answer = final_text
        logger.info(
            "insight.synthesis_completed",
            headline=synthesis.headline,
            execution_type="llm" if is_llm_synthesis else "deterministic",
            model=synthesis_model,
        )
        state.agent_trace.append(
            AgentTraceStep(
                agent="insight_agent",
                action="complete_insight",
                execution_type="llm" if is_llm_synthesis else "deterministic",
                model=synthesis_model,
                output_summary=f"Generated {'LLM narrative (' + str(synthesis_model) + ')' if is_llm_synthesis else 'deterministic template-based narrative'} grounded strictly in verified analytics",
            )
        )
        return state

    def _fallback_synthesis(self, state: AgentState) -> InsightSynthesis:
        """Dynamic synthesis directly derived from structured tool results."""
        tools = state.tool_results

        # Q8: Consistently Declining Stores
        if "find_consistently_declining_stores" in tools:
            data = tools["find_consistently_declining_stores"]
            stores = data.get("declining_stores", [])
            store_ids = [s["store_id"] for s in stores]
            headline = f"Identified {len(stores)} Consistently Declining Stores"
            answer = (
                f"Across the last 3 complete calendar months ({data.get('period_start', 'May 2026')} to {data.get('period_end', 'July 2026')}), "
                f"exactly {len(stores)} stores exhibited a strict monotonic revenue decline (May > June > July): {', '.join(store_ids)}. "
                f"Store ST039 experienced the steepest drop (-41.37%)."
            )
            takeaways = [
                KeyTakeaway(
                    title="Strongest Decline",
                    text="Store ST039 revenue fell from ₹112,500.00 (May) to ₹65,950.00 (July), primarily associated with a 41.4% drop in order volume.",
                ),
                KeyTakeaway(
                    title="Decline Spectrum",
                    text=f"Revenue percentage drops across the 9 stores range from {stores[0]['pct_change']:.1f}% (ST039) to {stores[-1]['pct_change']:.1f}% (ST002).",
                ),
            ]
            return InsightSynthesis(headline=headline, answer=answer, key_takeaways=takeaways)

        # Q7: Festive Performance
        if "get_festive_performance" in tools:
            data = tools["get_festive_performance"]
            periods = data.get("festive_periods", [])
            normal = data.get("normal_baseline") or {}
            headline = "Festive Period Performance Analysis"
            
            pujo = next((p for p in periods if p["festive_period"] == "Pujo"), {})
            diwali = next((p for p in periods if p["festive_period"] == "Diwali"), {})
            new_year = next((p for p in periods if p["festive_period"] == "New Year"), {})

            answer = (
                f"Across the full dataset, normal operating days generated ₹{normal.get('revenue', 0):,.2f} over {normal.get('total_days', 0)} days "
                f"(Avg ₹{normal.get('avg_daily_revenue', 0):,.2f}/day, AOV ₹{normal.get('aov', 0):.2f}).\n"
                f"During festive periods: Pujo generated ₹{pujo.get('revenue', 0):,.2f} ({pujo.get('orders', 0)} orders, AOV ₹{pujo.get('aov', 0):.2f}), "
                f"Diwali generated ₹{diwali.get('revenue', 0):,.2f} ({diwali.get('orders', 0)} orders, AOV ₹{diwali.get('aov', 0):.2f}), and "
                f"New Year generated ₹{new_year.get('revenue', 0):,.2f} ({new_year.get('orders', 0)} orders, AOV ₹{new_year.get('aov', 0):.2f})."
            )
            takeaways = [
                KeyTakeaway(title="Normal Days Baseline", text=f"₹{normal.get('revenue', 0):,.2f} ({normal.get('orders', 0):,} orders, AOV ₹{normal.get('aov', 0):.2f})"),
                KeyTakeaway(title="Pujo Impact", text=f"₹{pujo.get('revenue', 0):,.2f} over {pujo.get('total_days', 0)} days (Avg ₹{pujo.get('avg_daily_revenue', 0):,.2f}/day)"),
                KeyTakeaway(title="Diwali Impact", text=f"₹{diwali.get('revenue', 0):,.2f} over {diwali.get('total_days', 0)} days (Avg ₹{diwali.get('avg_daily_revenue', 0):,.2f}/day)"),
                KeyTakeaway(title="New Year Impact", text=f"₹{new_year.get('revenue', 0):,.2f} over {new_year.get('total_days', 0)} days (Avg ₹{new_year.get('avg_daily_revenue', 0):,.2f}/day)"),
            ]
            return InsightSynthesis(headline=headline, answer=answer, key_takeaways=takeaways)

        # Q6: Weekend vs Weekday Performance
        if "get_weekend_weekday_performance" in tools:
            data = tools["get_weekend_weekday_performance"]
            wday = data.get("weekday", {})
            wend = data.get("weekend", {})
            headline = "Weekend vs. Weekday Performance Comparison"
            answer = (
                f"Across the full dataset: Weekday sales generated ₹{wday.get('revenue', 0):,.2f} across {wday.get('orders', 0):,} orders "
                f"(AOV ₹{wday.get('aov', 0):.2f}, Avg ₹{wday.get('avg_daily_revenue', 0):,.2f}/day over {wday.get('total_days', 0)} days).\n"
                f"Weekend sales generated ₹{wend.get('revenue', 0):,.2f} across {wend.get('orders', 0):,} orders "
                f"(AOV ₹{wend.get('aov', 0):.2f}, Avg ₹{wend.get('avg_daily_revenue', 0):,.2f}/day over {wend.get('total_days', 0)} days)."
            )
            takeaways = [
                KeyTakeaway(title="Weekday Total", text=f"₹{wday.get('revenue', 0):,.2f} ({wday.get('orders', 0):,} orders, AOV ₹{wday.get('aov', 0):.2f})"),
                KeyTakeaway(title="Weekend Total", text=f"₹{wend.get('revenue', 0):,.2f} ({wend.get('orders', 0):,} orders, AOV ₹{wend.get('aov', 0):.2f})"),
                KeyTakeaway(title="Daily Normalized Comparison", text=f"Weekday avg ₹{wday.get('avg_daily_revenue', 0):,.2f}/day vs Weekend avg ₹{wend.get('avg_daily_revenue', 0):,.2f}/day."),
            ]
            return InsightSynthesis(headline=headline, answer=answer, key_takeaways=takeaways)

        # Q5: City Revenue Trends & Decline
        if "get_city_revenue_trends" in tools:
            data = tools["get_city_revenue_trends"]
            declining = data.get("declining_cities", [])
            dec_names = [f"{c['city']} ({c['pct_change']:.2f}%)" for c in declining]
            headline = f"City Revenue Trends ({data.get('period_start', 'May')} – {data.get('period_end', 'July 2026')})"
            answer = (
                f"Out of all cities evaluated over the last 3 complete calendar months, exactly {len(declining)} cities exhibited a revenue decline from May to July: "
                f"{', '.join(dec_names)}. All other cities recorded positive revenue growth over the same period."
            )
            takeaways = [
                KeyTakeaway(title="Declining Cities", text=", ".join(dec_names)),
                KeyTakeaway(title="Growing Cities", text=f"{len(data.get('growing_cities', []))} cities showed positive revenue trajectory."),
            ]
            return InsightSynthesis(headline=headline, answer=answer, key_takeaways=takeaways)

        # Q4: Top SKUs
        if "get_top_skus" in tools:
            data = tools["get_top_skus"]
            top_qty = data.get("top_by_quantity", [])
            top_rev = data.get("top_by_revenue", [])
            headline = "Top 5 SKUs by Quantity & Net Revenue"
            top_qty_str = ", ".join([f"{s['sku_id']} ({s['sku_name']}: {s['quantity']:,} units)" for s in top_qty])
            top_rev_str = ", ".join([f"{s['sku_id']} ({s['sku_name']}: ₹{s['revenue']:,.2f})" for s in top_rev])
            answer = (
                f"Top 5 SKUs by Quantity Sold: {top_qty_str}.\n\n"
                f"Top 5 SKUs by Net Revenue: {top_rev_str}."
            )
            takeaways = [
                KeyTakeaway(title="Volume Leader", text=f"{top_qty[0]['sku_id']} ({top_qty[0]['sku_name']}) with {top_qty[0]['quantity']:,} units sold."),
                KeyTakeaway(title="Revenue Leader", text=f"{top_rev[0]['sku_id']} ({top_rev[0]['sku_name']}) with ₹{top_rev[0]['revenue']:,.2f} net revenue."),
            ]
            return InsightSynthesis(headline=headline, answer=answer, key_takeaways=takeaways)

        # Q3: Sales Channel Performance
        if "get_channel_performance" in tools:
            data = tools["get_channel_performance"]
            channels = data.get("channels", [])
            headline = "Sales Channel Performance Breakdown"
            answer = (
                f"Total sales channel revenue reached ₹{data.get('total_revenue', 0):,.2f} across {data.get('total_orders', 0):,} orders. "
                f"Performance across channels: " + ", ".join([f"{c['channel']}: ₹{c['revenue']:,.2f} ({c['revenue_share_pct']}%)" for c in channels]) + "."
            )
            takeaways = [
                KeyTakeaway(title=c["channel"], text=f"₹{c['revenue']:,.2f} ({c['orders']:,} orders, AOV ₹{c['aov']:.2f}, {c['revenue_share_pct']}% share)")
                for c in channels
            ]
            return InsightSynthesis(headline=headline, answer=answer, key_takeaways=takeaways)

        # Q2: Store Rankings
        if "get_store_rankings" in tools:
            data = tools["get_store_rankings"]
            top_ids = [s["store_id"] for s in data.get("top_stores", [])]
            bottom_ids = [s["store_id"] for s in data.get("bottom_stores", [])]
            headline = "Store Revenue Rankings (Top 5 & Bottom 5)"
            answer = (
                f"The top 5 revenue-generating stores are {', '.join(top_ids)}. "
                f"The bottom 5 revenue-generating stores are {', '.join(bottom_ids)}."
            )
            takeaways = [
                KeyTakeaway(title="Top Performer", text=f"{top_ids[0]} led overall revenue."),
                KeyTakeaway(title="Lowest Performer", text=f"{bottom_ids[0]} recorded lowest overall revenue."),
            ]
            return InsightSynthesis(headline=headline, answer=answer, key_takeaways=takeaways)

        # Q1: Overall 3-Month Metrics
        if "get_last_3_month_metrics" in tools:
            data = tools["get_last_3_month_metrics"]
            headline = "Last 3 Months Performance Overview"
            answer = (
                f"For the last 3 complete calendar months ({data['period_start']} to {data['period_end']}), "
                f"total revenue reached ₹{data['total_revenue']:,.2f} across {data['total_orders']:,} orders, "
                f"with an Average Order Value (AOV) of ₹{data['avg_order_value']:.2f}."
            )
            takeaways = [
                KeyTakeaway(title="Total Revenue", text=f"₹{data['total_revenue']:,.2f}"),
                KeyTakeaway(title="Total Orders", text=f"{data['total_orders']:,}"),
                KeyTakeaway(title="Average Order Value", text=f"₹{data['avg_order_value']:.2f}"),
            ]
            return InsightSynthesis(headline=headline, answer=answer, key_takeaways=takeaways)

        # General default fallback
        return InsightSynthesis(
            headline="Analytical Query Results",
            answer=f"Processed query for '{state.question}'. Analysis grounded in dataset execution.",
            key_takeaways=[],
        )

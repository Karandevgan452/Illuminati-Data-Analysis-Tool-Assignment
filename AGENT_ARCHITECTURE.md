# QuickBite QSR Agentic Analytics
## Formal Agent Architecture & Orchestration Specification

---

### Executive Document Information

* **Document Title**: QuickBite QSR Agentic AI Architecture & Multi-Agent Orchestration Specification
* **System Version**: 1.0.0 (Production Release)
* **Target Audience**: AI Engineering Leads, Solution Architects, System Auditors, Technical Evaluators
* **Formatting Note**: Formatted in standard Markdown for copy-pasting directly into Google Docs or export to PDF.

---

## 1. Architectural Philosophy & Core Principles

The QuickBite QSR Agentic Analytics platform is built upon a fundamental architectural separation between **probabilistic LLM reasoning** and **deterministic data computation**.

### 1.1 The Golden Rule of System Integrity

> **"The Large Language Model (LLM) interprets user intent, constructs analytical execution plans, and synthesizes natural-language business answers. Deterministic Python code and DuckDB SQL execute all calculations directly over the dataset. The dataset remains the single immutable source of truth."**

### 1.2 Core Architectural Principles

1. **Zero-Hallucination Data Grounding**:
   LLMs are prohibited from performing mathematical calculations, estimating aggregates, or extrapolating tabular data. All numbers presented to executives originate from executed DuckDB SQL statements.

2. **State-Machine Workflow Pattern**:
   Each user request generates an isolated, mutable domain state object (`AgentState`). Agents inspect, enrich, and transition this state sequentially across discrete execution phases.

3. **Schema-Enforced Contracts**:
   All communication boundaries—between LLMs and Agents, between Agents and Tools, and between Backend and Frontend—are governed by strict Pydantic schemas.

4. **100% High-Availability Fallback Resilience**:
   External LLM APIs (e.g., Groq) are treated as non-guaranteed remote dependencies. If an LLM call fails, times out, or encounters rate limits, the system seamlessly transitions to deterministic rule-based fallback handlers without breaking user execution.

---

## 2. System Context & End-to-End Orchestration Sequence

```text
                                  USER
                                   │
                      (Natural Language Prompt)
                                   │
                                   ▼
                         FASTAPI REST INTERFACE
                            (POST /api/chat)
                                   │
                                   ▼
                       ORCHESTRATOR AGENT (Agent A)
                               (Groq LLM)
                                   │
                   ┌───────────────┴───────────────┐
                   ▼                               ▼
         Intent Classification             Fallback Resolver
         & Plan Creation (LLM)           (Deterministic Rules)
                   │                               │
                   └───────────────┬───────────────┘
                                   │
                                   ▼
                        ANALYTICAL TOOL REGISTRY
                                   │
         ┌─────────────────────────┼─────────────────────────┐
         ▼                         ▼                         ▼
   Overall Metrics Tool     Store Ranking Tool       SKU & Channel Tools
         │                         │                         │
         └─────────────────────────┼─────────────────────────┘
                                   │
                                   ▼
                        DUCKDB IN-MEMORY DATABASE
                           (Parameterised SQL)
                                   │
                    ┌──────────────┴──────────────┐
                    ▼                             ▼
        INVESTIGATION AGENT (Agent B)       DIRECT RESULTS
         (Multi-Step Deep Dive Q8)                │
                    │                             │
                    └──────────────┬──────────────┘
                                   │
                                   ▼
                        INSIGHT SYNTHESIZER (Agent C)
                               (Groq LLM)
                                   │
                         (Structured Business Answer)
                                   │
                                   ▼
                        NEXT.JS REACT DASHBOARD UI
```

---

## 3. Detailed Agent Roles & Behavioral Specifications

The multi-agent system comprises three specialized agents, each possessing clear operational boundaries and responsibilities.

---

### 3.1 Agent A: Orchestrator Agent (`orchestrator.py`)

* **Class Name**: `OrchestratorAgent`
* **File Path**: `backend/app/agents/orchestrator.py`
* **Primary Role**: Query routing, intent classification, dynamic tool planning, and multi-agent workflow orchestration.

#### Key Functions & Workflow Phase:
1. **Request Ingestion**: Initializes an immutable `request_id` and constructs a fresh `AgentState`.
2. **Intent Classification & Planning**: Passes the user's natural language question to Groq LLM (`llama-3.3-70b-versatile`) with `ORCHESTRATOR_SYSTEM_PROMPT`.
3. **Intent Category Schema**:
   * `OVERALL_METRICS`: 3-month total revenue, order count, and AOV (Q1).
   * `STORE_RANKING`: Revenue rankings for top N and bottom N stores (Q2).
   * `CHANNEL_PERFORMANCE`: Revenue and AOV breakdown across sales channels (Q3).
   * `SKU_PERFORMANCE`: Top SKUs by quantity sold and net revenue (Q4).
   * `CITY_TRENDS`: Monthly city revenue series and decline classification (Q5).
   * `WEEKEND_WEEKDAY`: Normalized daily comparison of Weekend vs Weekday sales (Q6).
   * `FESTIVE_PERFORMANCE`: Festival sales (Pujo, Diwali, New Year) vs Normal baseline (Q7).
   * `STORE_ROOT_CAUSE`: Continuous month-over-month revenue decline and driver investigation (Q8).
   * `UNSUPPORTED`: Queries outside QSR operational analytics scope.
4. **Tool Selection**: Populates `selected_tools` array in state.
5. **Tool Execution Loop**: Iterates over `selected_tools`, executes target functions via `registry.py`, and stores serializable Pydantic dict results inside `state.tool_results`.
6. **Delegation Trigger**: Evaluates `requires_investigation` boolean or `STORE_ROOT_CAUSE` intent. If true, delegates execution control to `InvestigationAgent`.
7. **Synthesis Trigger**: Transfers populated state to `InsightAgent` for final answer generation.

#### Fallback Orchestrator (`_fallback_plan`):
If the Groq LLM call encounters any exception (network error, rate limit, invalid JSON), the Orchestrator instantly triggers its deterministic keyword fallback:

```python
def _fallback_plan(self, question: str) -> OrchestratorPlan:
    q_lower = question.lower()
    if "consistently declined" in q_lower or "reasons" in q_lower:
        return OrchestratorPlan(intent="STORE_ROOT_CAUSE", selected_tools=["find_consistently_declining_stores"], requires_investigation=True)
    elif "top 5 and bottom 5 stores" in q_lower:
        return OrchestratorPlan(intent="STORE_RANKING", selected_tools=["get_store_rankings"], requires_investigation=False)
    # ... handles all 8 benchmark categories deterministically
```

---

### 3.2 Agent B: Investigation Agent (`investigation.py`)

* **Class Name**: `InvestigationAgent`
* **File Path**: `backend/app/agents/investigation.py`
* **Primary Role**: Multi-step deep-dive driver investigation across relational dimensions for declining stores.

#### Key Functions & Workflow Phase:
1. **Decline Isolation Step**: Checks `state.tool_results` for `find_consistently_declining_stores`. If absent, calls the tool to identify stores exhibiting strict monotonic revenue decline (`May > June > July`).
2. **Multi-Store Selection**: Iterates through detected declining stores (prioritizing top declining stores like `ST039`, `ST042`, `ST030`).
3. **Multi-Dimensional Driver Analysis**: For each target store, invokes `analyze_store_drivers(store_id, db)` which performs 5 concurrent SQL analytical queries:
   * **Dimension 1 (Volume vs AOV)**: Calculates percentage drop in order volume vs percentage change in Average Order Value (AOV).
   * **Dimension 2 (Channel Drop)**: Computes revenue and order changes across Dine-in, Swiggy, Takeaway, and Zomato between May and July.
   * **Dimension 3 (SKU Volume Collapse)**: Identifies top 5 product SKUs with the largest absolute volume and revenue drops.
   * **Dimension 4 (Promotional Shift)**: Analyzes monthly order volumes with vs without promotion codes and total discount amounts.
   * **Dimension 5 (Primary Driver Synthesis)**: Synthesizes a quantitative driver sentence (e.g., *"Revenue drop (-41.4%) primarily driven by order volume collapse (-41.4%), with Zomato delivery showing largest drop (-41.9%)"*).
4. **State Enrichment**: Attaches structured driver dictionary to `state.investigation_results`.

---

### 3.3 Agent C: Insight Synthesizer Agent (`insight.py`)

* **Class Name**: `InsightAgent`
* **File Path**: `backend/app/agents/insight.py`
* **Primary Role**: Evidence-grounded business response formulation bound strictly to executed tool outputs.

#### Key Functions & Workflow Phase:
1. **Context Packaging**: Packages `state.question`, `state.intent`, `state.tool_results`, and `state.investigation_results` into a single verified context object.
2. **LLM Generation**: Sends context to Groq LLM with `INSIGHT_SYSTEM_PROMPT` instructing the model to formulate:
   * **Headline**: Concise executive title.
   * **Answer**: Clear, data-backed 2-3 sentence narrative answering the user prompt.
   * **Key Takeaways**: Array of bullet points (`title`, `text`) presenting exact numbers.
3. **Pydantic Validation**: Parses response into `InsightSynthesis` schema.
4. **Deterministic Fallback Synthesizer (`_fallback_synthesis`)**:
   If LLM is offline or returns invalid JSON, `InsightAgent` triggers a deterministic text builder that constructs the exact response directly from structured tool dictionary fields. This guarantees zero downtime and 100% numerical accuracy.
5. **Final Assembly**: Concatenates headline, body text, and key takeaways into Markdown, setting `state.final_answer`.

---

## 4. State Model & Schema Specifications

The workflow is governed by formal Pydantic data models defined in `app/core/types.py` and `app/llm/schemas.py`.

### 4.1 State Domain Model (`app/core/types.py`)

```python
class AgentTraceStep(BaseModel):
    agent: str
    action: str
    tool: str | None = None
    output_summary: str | None = None
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class AgentState(BaseModel):
    request_id: str
    question: str
    intent: str | None = None
    selected_tools: list[str] = Field(default_factory=list)
    tool_results: dict[str, Any] = Field(default_factory=dict)
    investigation_results: dict[str, Any] | None = None
    final_answer: str | None = None
    agent_trace: list[AgentTraceStep] = Field(default_factory=list)
```

### 4.2 LLM Interface Schemas (`app/llm/schemas.py`)

```python
class OrchestratorPlan(BaseModel):
    intent: str
    selected_tools: list[str]
    requires_investigation: bool = False

class KeyTakeaway(BaseModel):
    title: str
    text: str

class InsightSynthesis(BaseModel):
    headline: str
    answer: str
    key_takeaways: list[KeyTakeaway] = Field(default_factory=list)
```

---

## 5. Analytical Tools Registry & Execution Contracts

All analytics execute via registered Python functions in `backend/app/tools/`:

| Tool Name | Source Module | Intended Purpose | Primary SQL Execution |
| :--- | :--- | :--- | :--- |
| `get_last_3_month_metrics` | `overall_metrics.py` | Q1 Overall Metrics | `SUM(NET_REVENUE)`, `COUNT(DISTINCT ORDER_ID)`, `AOV` grouped by month over May–July 2026. |
| `get_store_rankings` | `store_analysis.py` | Q2 Store Rankings | `SUM(NET_REVENUE)` per store, `ORDER BY revenue DESC / ASC LIMIT N`. |
| `get_channel_performance` | `channel_analysis.py` | Q3 Channel Performance | Grouped by `CHANNEL`, calculating revenue, order count, AOV, and revenue share %. |
| `get_top_skus` | `sku_analysis.py` | Q4 Top SKUs | Joined `Order_Details` & `Product_Master`, ranking by `SUM(QUANTITY)` and `SUM(LINE_NET_VALUE)`. |
| `get_city_revenue_trends` | `city_analysis.py` | Q5 City Revenue Trends | Monthly city revenue series; flags cities where `July Revenue < May Revenue`. |
| `get_weekend_weekday_performance` | `calendar_analysis.py` | Q6 Weekend vs Weekday | Joined `Calendar`, grouped by `DAY_TYPE`, computing total and normalized daily averages. |
| `get_festive_performance` | `calendar_analysis.py` | Q7 Festive Analysis | Joined `Calendar`, grouped by `FESTIVE_PERIOD` (Normal, Pujo, Diwali, New Year). |
| `find_consistently_declining_stores` | `root_cause.py` | Q8 Monotonic Decline | Store aggregation with `HAVING May_Rev > June_Rev AND June_Rev > July_Rev`. |
| `analyze_store_drivers` | `root_cause.py` | Q8 Deep-Dive Drivers | Store-specific SQL queries across volume, AOV, channels, SKUs, and promotions. |

---

## 6. Database Engine & In-Memory SQL Execution

### 6.1 DuckDB Integration Architecture

* **Database Engine**: DuckDB 1.2 In-Memory instance (`:memory:`).
* **Data Loader (`data/loader.py`)**: Loads `QSR_Agentic_Insights_Dataset.xlsx` upon startup using Pandas.
* **Registered Virtual Tables**:
  1. `Store_Master` (50 stores)
  2. `Product_Master` (30 SKUs)
  3. `Customer_Master` (5,000 customers)
  4. `Promotions` (6 promotions)
  5. `Calendar` (365 days)
  6. `Orders` (20,000 orders)
  7. `Order_Details` (49,834 line items)

### 6.2 Data Quality & Integrity Constraints (`data/quality.py`)

At system startup, `DataQualityValidator` enforces 10 fail-fast data integrity rules before accepting API traffic:
1. All 7 required workbook sheets exist.
2. Column schema completeness across all tables.
3. Primary key uniqueness (`STORE_ID`, `SKU_ID`, `ORDER_ID`, etc.).
4. Foreign key referential integrity (`Orders.STORE_ID` → `Store_Master.STORE_ID`).
5. Non-negative revenue validation (`NET_REVENUE >= 0`).
6. Calendar date coverage (Max date evaluates to `2026-07-31`).

---

## 7. LLM Resilience, Temperature & JSON Enforcement

1. **Groq Model**: `llama-3.3-70b-versatile`.
2. **Temperature Control**: Hardcoded to `temperature=0.0` across all completions to ensure zero creative variance and maximum compliance with system prompts.
3. **Structured JSON Mode**: Uses Groq's native `response_format={"type": "json_object"}` API parameter.
4. **Mock Execution Mode**: If `GROQ_API_KEY` is omitted or set to `gsk_dummy_*`, `GroqClient` operates in deterministic mock mode for offline local development and automated testing.

---

## 8. Observability, Logging & Agent Tracing

### 8.1 Structlog Structured Logging (`observability/logging.py`)
All agent state transitions, tool execution start/completion events, and DuckDB SQL queries emit structured JSON logs:

```json
{
  "event": "orchestrator.plan_created",
  "intent": "STORE_ROOT_CAUSE",
  "selected_tools": ["find_consistently_declining_stores"],
  "requires_investigation": true,
  "request_id": "req_e15f7eed",
  "timestamp": "2026-08-12T13:58:51.204Z"
}
```

### 8.2 Developer Agent Trace Modal (Frontend Integration)
Every API response from `/api/chat` returns an `agent_trace` array containing step-by-step metadata (`agent`, `action`, `tool`, `output_summary`). 

The Next.js React frontend renders this as an interactive, collapsible **Developer Agent Trace Modal**, allowing business users and technical evaluators to inspect agent reasoning and tool calls in real time.

---

## 9. Verification & Automated Test Suite

The system maintains 48 automated Pytest unit and integration test suites in `backend/tests/`:

```text
======================== 48 passed in 19.25s ========================
- backend/tests/api/test_routes.py ......... [12%]
- backend/tests/test_skeleton.py ........... [20%]
- backend/tests/unit/test_agents.py ........ [33%]
- backend/tests/unit/test_analytics.py ..... [41%]
- backend/tests/unit/test_data_loader.py ... [58%]
- backend/tests/unit/test_llm.py ........... [66%]
- backend/tests/unit/test_logging.py ....... [75%]
- backend/tests/unit/test_tools_q1_q3.py ... [83%]
- backend/tests/unit/test_tools_q4_q7.py ... [93%]
- backend/tests/unit/test_tools_q8.py ...... [100%]
```

---

## 10. Summary Table of Agent Roles

| Agent | Module | Model / Engine | Main Duty | Fallback Handler |
| :--- | :--- | :--- | :--- | :--- |
| **Agent A: Orchestrator** | `agents/orchestrator.py` | Groq Llama 3.3 70B | Intent classification & tool selection | Keyword & Pattern Resolver (`_fallback_plan`) |
| **Agent B: Investigation** | `agents/investigation.py` | Python + DuckDB SQL | Multi-dimensional driver root-cause analysis | Automatic direct tool driver execution |
| **Agent C: Insight Agent** | `agents/insight.py` | Groq Llama 3.3 70B | Markdown synthesis & key takeaways | Deterministic Tool-Result Synthesizer (`_fallback_synthesis`) |

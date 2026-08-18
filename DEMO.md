# QuickBite QSR Agentic Analytics — Easy-to-Speak 5-Minute Video Demo Script

> **How to Record**:
> 1. **Part 1 (0:00 – 1:45)**: Keep screen on **Core Architectural Diagram**. Point to each box as you explain it using the detailed breakdown below.
> 2. **Part 2 (1:45 – 5:00)**: Switch screen to **Deployed Web App URL**. Click buttons and type as guided in Part 2.

---

## PART 1: Architecture Diagram & Component Breakdown (0:00 – 1:45)

**Screen**: Display the Core Architectural Diagram below.

```text
                                  USER
                                   │
                         (Natural Language Question)
                                   │
                                   ▼
                        ORCHESTRATOR AGENT (Agent A)
                               (Groq LLM)
                                   │
                        "What analysis is needed?"
                                   │
                                   ▼
                             TOOL REGISTRY
                                   │
         ┌─────────────────────────┼─────────────────────────┐
         ▼                         ▼                         ▼
   Overall Metrics Tool     Store Ranking Tool       SKU & Channel Tools
         │                         │                         │
         └─────────────────────────┼─────────────────────────┘
                                   │
                                   ▼
                         DUCKDB ANALYTICS SERVICE
                                   │
                           (Real SQL Execution)
                                   │
                    ┌──────────────┴──────────────┐
                    ▼                             ▼
         INVESTIGATION AGENT (Agent B)      DIRECT RESULTS
          (Multi-step Q8 Root-Cause)              │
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
                         NEXT.JS REACT DASHBOARD
```

---

### Spoken Script — Diagram Box-by-Box Explanation:

> *"Hi everyone! Welcome to the demo of **QuickBite QSR Agentic Analytics**.
>
> **The Problem Solved**: QSR business executives need instant answers across 50 stores, 20,000 orders, and 50,000 line items. Static dashboards can't handle custom questions, while uploading spreadsheets to public LLMs causes hallucinations and privacy risks.
>
> **Our Core Philosophy**: 
> *'The LLM interprets intent and plans tools. Deterministic code and DuckDB SQL calculate all numbers.'*
>
> Let's walk through every single component of our Architecture Diagram:
>
> 1. **User Input**: A business executive asks a natural language question (e.g. *'What was our revenue in the last 3 months?'* or *'Which stores consistently declined?'*).
>
> 2. **Orchestrator Agent (Agent A)**: Powered by Groq Llama 3.3 70B. It interprets the question, classifies the business intent (e.g., `OVERALL_METRICS`, `STORE_RANKING`, `STORE_ROOT_CAUSE`), and creates an execution plan.
>
> 3. **Fallback Orchestrator**: If the Groq LLM API is unavailable, rate-limited, or unconfigured, a deterministic keyword-matching engine takes over instantly—guaranteeing **100% system uptime**.
>
> 4. **Tool Registry**: A central registry (`registry.py`) that maps the Orchestrator's intent to specific Python analytical tools:
>    * **Overall Metrics Tool (`overall_metrics.py`)**: Computes 3-month total net revenue, order volume, Average Order Value (AOV), and monthly breakdowns for Q1.
>    * **Store Ranking Tool (`store_analysis.py`)**: Ranks stores by net revenue to pull Top 5 and Bottom 5 performance for Q2.
>    * **Sales Channel Tool (`channel_analysis.py`)**: Calculates revenue, orders, AOV, and percentage share across Dine-in, Swiggy, Takeaway, and Zomato for Q3.
>    * **SKU Analysis Tool (`sku_analysis.py`)**: Aggregates order line items to find Top 5 SKUs by volume sold and Top 5 SKUs by revenue for Q4.
>    * **City Trends Tool (`city_analysis.py`)**: Computes monthly city revenue series and isolates declining cities for Q5.
>    * **Calendar Tool (`calendar_analysis.py`)**: Compares Weekend vs Weekday performance (Q6) and Festive periods (Pujo, Diwali) vs Normal baselines (Q7).
>    * **Consistently Declining Stores Tool (`root_cause.py`)**: Filters stores with strict month-over-month revenue drop (`May > June > July`) for Q8.
>
> 5. **DuckDB Analytics Service**: An in-memory SQL execution engine (`:memory:`) running over pre-loaded Excel tables (`Orders`, `Order_Details`, `Store_Master`, etc.) providing sub-millisecond query results.
>
> 6. **Investigation Agent (Agent B)**: Automatically triggered on root-cause questions (Q8). It takes declining stores and executes multi-step driver analysis across order volume, AOV shifts, channel drop rates, top declining SKUs, and promo usage.
>
> 7. **Insight Synthesizer Agent (Agent C)**: Uses Groq LLM to format the verified SQL results into a clean, structured Markdown response with executive headlines and key takeaways.
>
> 8. **Next.js React Dashboard**: Renders interactive summary metric cards, Recharts visualizations, dynamic data tables, and a live Developer Agent Trace modal.
>
> **Stack, Deployment & CI/CD**:
> * **Unified Single-Server**: FastAPI serves both REST API endpoints and static Next.js frontend builds from a single Docker container.
> * **CI/CD & Testing**: 48 Pytest unit tests running on GitHub Actions.
> * **Render Free Tier Note**: Hosted on Render Free Tier. Free instances sleep on inactivity, so the initial load takes ~30-50 seconds, after which queries execute in sub-milliseconds.
>
> Now, let's open the deployed app!"*

---

## PART 2: Live Deployed App (1:45 – 5:00)

**Screen**: Switch browser to the **Deployed Web App URL**.

---

### Step 1: Overall 3-Month Metrics & Trace Modal (1:45 – 2:30)

**Action**: Click **Q1** in the sidebar. Then click **Developer Trace** pill at bottom.

**Spoken Script**:
> *"Here is our live deployed app. On the left are executive query shortcuts (Q1 through Q8).
>
> Let's click **Question 1**: *'What were total revenue, orders, and average order value for the last 3 months?'*
>
> `[Click Q1]`
>
> DuckDB calculates the exact numbers for May, June, and July 2026:
> * **Total Revenue**: ₹3.35 Million
> * **Total Orders**: 4,930
> * **Average Order Value**: ₹680.92
>
> Notice the top summary cards and revenue bar chart. 
> Now let's click **Developer Agent Trace** at the bottom. You can see the full transparent agent trace: Orchestrator created the plan, ran `get_last_3_month_metrics`, and Insight Agent synthesized the answer."*

---

### Step 2: Store Rankings, Channels & Top SKUs — Q2, Q3, Q4 (2:30 – 3:15)

**Action**: Click **Q2**, **Q3**, **Q4**.

**Spoken Script**:
> *"Now let's check **Question 2**: Top and Bottom 5 Stores.
> `[Click Q2]`
> *Store ST004 leads with ₹396k, while ST019 is lowest at ₹173k.*
>
> *Next, **Question 3**: Sales Channels.*
> `[Click Q3]`
> *We see sales broken down across Zomato (26.8%), Swiggy (26.3%), Dine-in (26.0%), and Takeaway (21.0%) with a live revenue share donut chart.*
>
> *Now **Question 4**: Top SKUs.*
> `[Click Q4]`
> ***Veg Burger 5** leads in volume (2,822 units), while **Non-Veg Pizza 4** leads in revenue (₹1.07 Million)."*

---

### Step 3: Cities, Calendar & Deep-Dive Q8 Root Cause (3:15 – 4:15)

**Action**: Click **Q5**, **Q6**, **Q7**, then click **Q8**.

**Spoken Script**:
> *"For trends:
> * **Q5 (City Trends)** identifies **Hyderabad (-4.03%)** and **Kolkata (-1.30%)** as the declining cities between May and July.
> * **Q6 & Q7** compare weekend vs weekday daily averages and festive periods like Pujo and Diwali.
>
> Now, the main feature: **Question 8 — Consistently Declining Stores & Root Cause**.
>
> `[Click Q8]`
>
> The Orchestrator hands this to **Agent B (Investigation Agent)**.
>
> Agent B applies strict monotonic decline (`May > June > July`) and finds **exactly 9 declining stores**, led by store **ST039 (-41.37% drop)**.
>
> Agent B then analyzes ST039's drivers: it reveals that ST039's drop from ₹112.5k to ₹65.9k was primarily caused by a **41.4% drop in order volume**, with Zomato delivery dropping -41.9% along with burger SKU volume drops."*

---

### Step 4: Dynamic Custom Query & Conclusion (4:15 – 5:00)

**Action**: Type `"Show me top 10 stores in May 2026"` into the chat box and press Send.

**Spoken Script**:
> *"Finally, our engine also extracts dynamic parameters from natural language questions.
>
> Let's type: `'Show me top 10 stores in May 2026'`.
>
> `[Type & Send]`
>
> The agent extracts `limit=10` and `start_date=2026-05-01`. DuckDB queries May 2026 sales, and our UI table dynamically expands to show **10 stores**.
>
> **To summarize**: QuickBite combines fast DuckDB SQL, multi-agent intelligence, and robust fallback resilience to deliver accurate business insights.
>
> Thank you!"*

---

## ⚡ Complete Diagram Component Reference Table

| Component Name | File / Location | Exact Function & What It Does |
| :--- | :--- | :--- |
| **User Input** | Frontend Chat Bar | Receives natural language question from executive. |
| **Orchestrator Agent (Agent A)** | `orchestrator.py` | Uses Groq Llama 3.3 70B to classify intent and plan tool execution. |
| **Fallback Orchestrator** | `orchestrator.py` (`_fallback_plan`) | Pattern-matching fallback engine ensuring 100% uptime if LLM fails. |
| **Tool Registry** | `registry.py` | Maps intent string to executable analytical functions. |
| **Overall Metrics Tool** | `overall_metrics.py` | Calculates Q1 total revenue, orders, AOV, and monthly breakdown. |
| **Store Ranking Tool** | `store_analysis.py` | Ranks stores by net revenue to pull top N & bottom N stores for Q2. |
| **Sales Channel Tool** | `channel_analysis.py` | Calculates revenue, orders, AOV & share % across 4 channels for Q3. |
| **SKU Analysis Tool** | `sku_analysis.py` | Calculates top SKUs by quantity sold and net revenue for Q4. |
| **City Trends Tool** | `city_analysis.py` | Computes monthly city revenue series and isolates declining cities for Q5. |
| **Calendar Analysis Tool** | `calendar_analysis.py` | Compares Weekend vs Weekday (Q6) and Festive vs Normal days (Q7). |
| **Declining Stores Tool** | `root_cause.py` | Filters stores satisfying strict monotonic decline (`May > June > July`) for Q8. |
| **DuckDB Analytics Service** | `duckdb_service.py` | Executes real, parameterized SQL queries over in-memory dataset tables. |
| **Investigation Agent (Agent B)**| `investigation.py` | Runs multi-step driver analysis (volume, AOV, channels, SKUs, promos) for Q8. |
| **Insight Agent (Agent C)** | `insight.py` | Synthesizes verified SQL data into Markdown response with key takeaways. |
| **Next.js React Dashboard** | `frontend/src/` | Displays chat timeline, metric cards, Recharts, data tables, and agent trace. |

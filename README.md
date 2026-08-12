# QuickBite Agentic Analytics — Production Platform Documentation

> **QuickBite QSR Agentic Decision-Support Platform**  
> An enterprise-grade, agentic AI analytics engine designed for QuickBite QSR operations. It interprets natural-language business questions, generates structured tool execution plans, executes deterministic SQL queries over DuckDB, conducts multi-step root-cause investigations, and synthesizes evidence-backed business insights.

---

## 1. Executive Summary & Architecture

### Core Architectural Principle

> **The LLM interprets intent and plans tools. Deterministic code and DuckDB perform calculations. The dataset remains the single source of truth. The final LLM synthesizes evidence.**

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

## 2. Codebase Architecture & Directory Structure

```text
Illuminati-Data-Analysis-Tool-Assignment/
├── PLAN.md                             # Master product implementation blueprint
├── README.md                           # Comprehensive documentation (this file)
├── IMPLEMENTATIONAL_TEST.md            # Execution manual & golden test suite
├── .env.example                        # Configuration template for backend & frontend
├── .gitignore                          # Git exclusion rules
├── QSR_Agentic_Insights_Dataset.xlsx  # Primary Excel source dataset (50 stores, 20k orders)
│
├── backend/                            # Python 3.12 / FastAPI / DuckDB Backend
│   ├── requirements.txt                # Backend dependencies
│   ├── app/
│   │   ├── main.py                     # FastAPI application entrypoint & middleware mounting
│   │   ├── core/                       # Core configuration, domain types, exceptions
│   │   │   ├── config.py               # pydantic-settings environment parser
│   │   │   ├── errors.py               # Exception hierarchy (QuickBiteError, DatasetValidationError)
│   │   │   └── types.py                # Domain models (AgentState, Period, AgentTraceStep)
│   │   ├── data/                       # Ingestion, catalog schemas, startup quality checks
│   │   │   ├── catalog.py              # Sheet schemas, PK/FK rules, column definitions
│   │   │   ├── loader.py               # Excel reader, datetime parser, DuckDB table registration
│   │   │   └── quality.py              # 10 startup dataset integrity validation rules
│   │   ├── analytics/                  # SQL Engine & Period Resolution
│   │   │   ├── duckdb_service.py       # Parameterized DuckDB query service
│   │   │   ├── period_resolver.py      # Dataset-relative time period resolver (May-July 2026)
│   │   │   └── metric_definitions.py   # Standardized SQL metric constants
│   │   ├── tools/                      # Analytical Tool Registry & Implementation
│   │   │   ├── registry.py             # Central tool registry mapping names to functions
│   │   │   ├── overall_metrics.py      # Q1: 3-Month metrics & monthly breakdown
│   │   │   ├── store_analysis.py       # Q2: Top 5 & Bottom 5 store rankings
│   │   │   ├── channel_analysis.py     # Q3: Sales channel performance & revenue share
│   │   │   ├── sku_analysis.py         # Q4: Top SKUs by quantity & net revenue
│   │   │   ├── city_analysis.py        # Q5: City revenue series & decline classification
│   │   │   ├── calendar_analysis.py    # Q6 & Q7: Weekend/Weekday & Festive performance
│   │   │   └── root_cause.py           # Q8: Strict monotonic decline & store driver analysis
│   │   ├── llm/                        # LLM Client, Prompts & Schemas
│   │   │   ├── groq_client.py          # Groq API client with fallback mock mode
│   │   │   ├── prompts.py              # System prompts for Orchestrator, Investigation, Insight
│   │   │   └── schemas.py              # Pydantic schemas (OrchestratorPlan, InsightSynthesis)
│   │   ├── agents/                     # Multi-Agent Workflow Implementation
│   │   │   ├── orchestrator.py         # Agent A: Query routing & plan creation
│   │   │   ├── investigation.py        # Agent B: Multi-step root-cause driver investigation
│   │   │   └── insight.py              # Agent C: Evidence-based response synthesizer
│   │   ├── api/                        # REST API Routes & Schemas
│   │   │   ├── schemas.py              # Request/Response payloads (ChatRequest, ChatResponse)
│   │   │   └── routes_chat.py          # POST /api/chat endpoint handler
│   │   └── observability/              # Centralized Logging & Tracing
│   │       ├── context.py              # Python contextvars for request_id / agent_run_id
│   │       ├── logging.py              # structlog JSON logger setup with secret redactor
│   │       └── middleware.py           # FastAPI HTTP request tracing middleware
│   └── tests/                          # Automated Pytest Test Suite
│       ├── test_skeleton.py            # App skeleton tests
│       ├── api/test_routes.py          # API route integration tests
│       └── unit/                       # Unit test suites (data, analytics, tools, agents, llm, logging)
│
└── frontend/                           # Next.js 14 / React 18 / Tailwind CSS UI
    ├── package.json                    # Node dependencies
    ├── next.config.js                  # Next.js config with API proxy rewrites
    ├── tailwind.config.js              # Tailwind styling config
    └── src/
        ├── app/                        # Next.js App Router (layout.tsx, page.tsx, globals.css)
        ├── components/                 # React UI Components
        │   ├── Header.tsx              # Executive header with backend health badge
        │   ├── SampleQuestions.tsx     # Q1–Q8 evaluation question shortcut buttons
        │   ├── ChatInterface.tsx       # Timeline, input bar, state management
        │   ├── MetricCards.tsx         # Revenue, Orders, AOV summary cards
        │   ├── DataTable.tsx           # Store rankings, SKU rankings, city trends, Q8 decline tables
        │   ├── AnalyticsCharts.tsx     # Recharts revenue trend bar chart & channel donut chart
        │   └── DeveloperTraceModal.tsx # Collapsible developer trace timeline modal
        ├── lib/api.ts                  # REST API client
        └── types/index.ts              # TypeScript interfaces
```

---

## 3. Business Metric Definitions

All analytics strictly enforce glossary rules to prevent mixing line-item values with order-level metrics:

| Metric | Calculation / SQL Formula | Source Column | Definition |
|---|---|---|---|
| **Billed Revenue** | `SUM(NET_REVENUE)` | `Orders.NET_REVENUE` | Final billed order value including tax. |
| **Order Volume** | `COUNT(DISTINCT ORDER_ID)` | `Orders.ORDER_ID` | Total count of distinct billed orders. |
| **Average Order Value (AOV)** | `SUM(NET_REVENUE) / COUNT(DISTINCT ORDER_ID)` | `Orders.NET_REVENUE` & `ORDER_ID` | Net revenue per order. |
| **SKU Quantity** | `SUM(QUANTITY)` | `Order_Details.QUANTITY` | Total units sold for a product. |
| **SKU Revenue** | `SUM(LINE_NET_VALUE)` | `Order_Details.LINE_NET_VALUE` | Total net revenue generated by line item. |

---

## 4. Dataset Specification & Quality Rules

Workbook File: `QSR_Agentic_Insights_Dataset.xlsx`

### Dimensions & Baselines

- **Stores:** 50 (`Store_Master`)
- **SKUs:** 30 (`Product_Master`)
- **Customers:** 5,000 (`Customer_Master`)
- **Promotions:** 6 (`Promotions`)
- **Calendar Days:** 365 (`Calendar`)
- **Orders:** 20,000 (`Orders`)
- **Order Details:** 49,834 (`Order_Details`)
- **Dataset Max Date:** `2026-07-31`
- **Full Dataset Revenue:** ₹13,612,030.05
- **Full Dataset Orders:** 20,000
- **Full Dataset AOV:** ₹680.60

### Startup Data Validation (Fail-Fast)

Upon startup, `DataQualityValidator` enforces 10 strict validation checks before serving queries:
1. Required sheets exist (`Store_Master`, `Product_Master`, `Customer_Master`, `Promotions`, `Calendar`, `Orders`, `Order_Details`).
2. Column schema completeness.
3. Primary Key uniqueness (`STORE_ID`, `SKU_ID`, `CUSTOMER_ID`, `PROMO_ID`, `DATE`, `ORDER_ID`, `ORDER_DETAIL_ID`).
4. Foreign Key referential integrity (`Orders.STORE_ID` -> `Store_Master`, `Order_Details.ORDER_ID` -> `Orders`, `Order_Details.SKU_ID` -> `Product_Master`).
5. Date range coverage (Max date must evaluate to `2026-07-31`).
6. Non-negative monetary values check (`NET_REVENUE`, `LINE_NET_VALUE` >= 0).
7. Calendar join coverage (all order dates must exist in `Calendar.DATE`).

If any check fails, `DatasetValidationError` is raised immediately to prevent serving corrupted analytics.

---

## 5. Time Period & Interpretation Rules

- **Dataset-Relative "Last 3 Months":** Evaluates relative to dataset max date `2026-07-31` (never using system clock).  
  Resolved period: **May 2026**, **June 2026**, **July 2026** (`2026-05-01` to `2026-07-31`).
- **Q5 City Revenue Decline:** Evaluated as `July Revenue < May Revenue`. (Declining cities: **Hyderabad** at -4.03% and **Kolkata** at -1.30%).
- **Q8 Strict Monotonic Store Decline:** Evaluated strictly as `May Revenue > June Revenue > July Revenue`.  
  Detected stores: **ST039, ST042, ST030, ST015, ST011, ST010, ST016, ST007, ST002** (exactly 9 stores).

---

## 6. Environment Variables

Template provided in `.env.example`:

```bash
# -----------------------------------------------------------------------------
# Backend (FastAPI / Python) Settings
# -----------------------------------------------------------------------------
GROQ_API_KEY=gsk_dummy_groq_api_key_placeholder
GROQ_MODEL=llama-3.3-70b-versatile
DATASET_PATH=QSR_Agentic_Insights_Dataset.xlsx
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=INFO
ENV=development

# -----------------------------------------------------------------------------
# Frontend (Next.js / React) Settings
# -----------------------------------------------------------------------------
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## 7. Installation & Quick Start

### Prerequisites
- Python 3.12+
- Node.js 20+ & npm

### Backend Setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env
```

### Run Backend Tests

```bash
PYTHONPATH=app .venv/bin/pytest tests
```

---

### Option A: Single-Server Unified Execution (Production / Local Preview)

Serve both the static Next.js frontend and FastAPI APIs from a single FastAPI server process on port 8000:

1. **Build the Next.js Static Export:**
   ```bash
   cd frontend
   npm install
   npm run build
   cd ..
   ```
   *This generates the static export inside `frontend/out/`.*

2. **Start the Unified FastAPI Server:**
   ```bash
   cd backend
   .venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```

3. **Access Application:**
   * **Unified Web App & Dashboard:** `http://localhost:8000`
   * **API Health Check:** `http://localhost:8000/api/health`
   * **API Swagger Documentation:** `http://localhost:8000/docs`

---

### Option B: Two-Server Local Development

Run backend and frontend separately with hot-reloading for local development:

1. **Start Backend FastAPI Server:**
   ```bash
   cd backend
   .venv/bin/uvicorn app.main:app --reload --port 8000
   ```
   Backend runs at: `http://localhost:8000`.

2. **Start Frontend Next.js Dev Server:**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
   Frontend runs at: `http://localhost:3000`.


---

## 8. Observability & Security

- **Structured JSON Logging:** Implemented using `structlog` outputting machine-readable JSON to `stdout`.
- **Request Tracing:** Every HTTP request receives or preserves an `X-Request-ID` header.
- **Secret Redaction:** Logs automatically scrub secret strings matching `gsk_*` or `GROQ_API_KEY`, replacing them with `[REDACTED_API_KEY]`.
- **SQL Safety:** No text-to-SQL or arbitrary code execution is permitted. The LLM only selects from registered analytical tools.

---

## 9. Docker Setup & CI/CD Deployment

### Local Docker Build & Run

Build and run the lightweight single-container application locally:

```bash
# Build Docker image
docker build -t quickbite-analytics:latest .

# Run container on port 8000
docker run -p 8000:8000 -e GROQ_API_KEY="your_groq_api_key" quickbite-analytics:latest
```

---

### Automated Deployment Workflow (`.github/workflows/deploy.yml`)

The repository includes a automated GitHub Actions workflow triggered on pushing version tags matching `v*` (e.g., `v1.0.0`):

1. **Trigger:** `git push origin v1.0.0`
2. **Build:** Builds the multi-stage Docker image (`Dockerfile`).
3. **Publish:** Tags and pushes the container to Docker Hub as both `<DOCKERHUB_USERNAME>/quickbite-analytics:v1.0.0` and `<DOCKERHUB_USERNAME>/quickbite-analytics:latest`.
4. **Deploy:** Automatically triggers Render Web Service deployment via Render Deploy Hook.

#### Required GitHub Repository Secrets

Configure the following secrets in GitHub Repository Settings (`Settings` → `Secrets and variables` → `Actions`):

* `DOCKERHUB_USERNAME`: Your Docker Hub username.
* `DOCKERHUB_TOKEN`: Your Docker Hub Personal Access Token (PAT).
* `RENDER_DEPLOY_HOOK_URL`: Your Render Web Service deploy hook URL (from Render Dashboard settings).
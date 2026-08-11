# QuickBite Agentic Analytics

An Agentic AI decision-support system built for the **QuickBite QSR** dataset. This application interprets natural language business questions, formulates structured execution plans, invokes deterministic analytical tools backed by DuckDB, performs multi-step root-cause investigations, and synthesizes evidence-backed business insights.

---

## Architecture Overview

```text
User Question
    │
    ▼
Orchestrator Agent (Groq LLM) ──► Intent & Tool Plan
    │
    ▼
Tool Registry ──► Analytical Tools (Deterministic Python & SQL)
    │
    ▼
DuckDB Database Service ──► Excel Dataset (Source of Truth)
    │
    ├──► Direct Analytical Result ──────────┐
    │                                       │
    ▼                                       ▼
Investigation Agent (Multi-step) ──► Insight Synthesizer Agent (Groq LLM)
                                            │
                                            ▼
                                   Structured Business Answer
```

### Core Architecture Principles

1. **LLM = Intent, Tool Planning, Interpretation, Synthesis**
2. **Code & SQL = Data Retrieval, Calculations, Strict Validation**
3. **Dataset = Source of Truth** — The LLM is never allowed to invent or calculate numbers directly.

---

## Key Business Metric Definitions

| Metric | Definition / Calculation | Source Column |
|---|---|---|
| **Revenue** | Billed revenue including taxes | `Orders.NET_REVENUE` |
| **Order Volume** | Unique order count | `COUNT(DISTINCT Orders.ORDER_ID)` |
| **AOV** | Average Order Value | `SUM(NET_REVENUE) / COUNT(DISTINCT ORDER_ID)` |
| **SKU Quantity** | Total units sold per SKU | `SUM(Order_Details.QUANTITY)` |
| **SKU Revenue** | Total net line value | `SUM(Order_Details.LINE_NET_VALUE)` |

---

## Dataset & Period Interpretation Rules

- **Maximum Dataset Date:** `2026-07-31`
- **Last 3 Calendar Months:** `May 2026`, `June 2026`, `July 2026` (determined relative to dataset max date, not machine clock).
- **Consistently Declined (Q8):** Defined strictly as monotonic decline across the 3 months: `May > June > July`.
- **City Decline (Q5):** First-to-last month decline: `July Revenue < May Revenue`.
- **Weekend vs Weekday (Q6):** Evaluated using `Calendar.DAY_TYPE`.
- **Festive vs Normal (Q7):** Evaluated across full dataset using `Calendar.FESTIVE_PERIOD`.

---

## Repository Structure

```text
.
├── PLAN.md                     # Master implementation plan & specification
├── README.md                   # Project documentation & setup guide
├── .env.example                # Sample environment configuration
├── .gitignore                  # Git exclusion rules
├── QSR_Agentic_Insights_Dataset.xlsx  # Source dataset
│
├── backend/                    # Python / FastAPI / DuckDB Backend
│   ├── app/
│   │   ├── main.py             # FastAPI entrypoint
│   │   ├── core/               # Configuration & error definitions
│   │   ├── data/               # Dataset loader, catalog & quality checks
│   │   ├── analytics/          # DuckDB engine, period resolver & SQL tools
│   │   ├── tools/              # Structured tool registry & implementations
│   │   ├── llm/                # Groq client, prompts & schemas
│   │   ├── agents/             # Orchestrator, Investigation & Insight agents
│   │   ├── api/                # REST endpoints (/api/chat, /api/health, etc.)
│   │   └── observability/      # Centralized logging & tracing middleware
│   ├── tests/                  # Unit, integration, agent & API tests
│   └── requirements.txt        # Backend dependencies
│
└── frontend/                   # Next.js / React / TypeScript UI
    ├── src/                    # Components, pages, & API client
    └── package.json            # Frontend dependencies
```

---

## Quick Start Guide

### Prerequisites

- Python 3.12+
- Node.js 20+ & npm

### Backend Setup

1. Navigate to `backend/`:
   ```bash
   cd backend
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Copy environment file:
   ```bash
   cp ../.env.example .env
   ```
3. Run tests:
   ```bash
   pytest
   ```
4. Start backend server:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

### Frontend Setup

1. Navigate to `frontend/`:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
2. Open browser at `http://localhost:3000`.
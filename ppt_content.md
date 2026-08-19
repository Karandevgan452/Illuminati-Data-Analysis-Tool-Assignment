slide 1 : 

 QUICKBITE QSR

Agentic Analytics & Decision-Support Platform

Natural language → deterministic analytics → evidence-backed business decisions

PRESENTER
Karan Devgan

ROLE
Full Stack Developer


slide 2 : 


QUICKBITE QSR

Business users don't want SQL. They want answers.

BUSINESS QUESTION

DATA ANALYSIS

BUSINESS DECISION

Revenue

Orders

What happened?
Isolate store locations with negative growth
Why did it happen?
Correlate with channel mix and SKU drops
What to investigate?
Rank & queue high-risk stores for operations

"Which stores declined consistently, and why?"

AOV

Stores

Channels

SKUs

Trends

THE CHALLENGE
"The challenge isn't generating SQL. It's turning an ambiguous question into a reliable chain of analysis."


slide 3 : 

 QUICKBITE QSR

AI reasons. Code calculates.

PROBABILISTIC

DETERMINISTIC

LLM / Probabilistic
Understand intent — Decodes ambiguous user query
Plan analysis — Maps logic before execution
Select tools — Picks registered analytical nodes
Investigate — Iterates on intermediate outputs
Synthesize evidence — Confirms final insight

Deterministic System
SQL — Structured query generation templates
Metrics — Hardcoded core business logic
Business rules — Inviolable analytical boundary
Data validation — Rigid schema & value checking
DuckDB — High-speed localized query execution
Calculations — Mathematical operations

❌ LLM → arbitrary SQL → database

✅ LLM → registered tool → deterministic SQL → evidence

"The dataset remains the single source of truth."



slide 4 : 


QUICKBITE QSR

From a question to an evidence-backed answer

FRONTEND / API

ORCHESTRATION

DETERMINISTIC ANALYTICS

AGENT LAYER & OUTPUT

Analytical Tools Layer

1. Direct
Result Path

2. Investigation
Agent

User
Asks question

Orchestrator
Agent A
Intent discovery & planning

Overall Metrics

Store Analysis

Channel Analysis

SKU Analysis

Insight Agent
Synthesizes evidence

Next.js
Dashboard UI

City Analysis

Calendar Analysis

Tool Registry
Exposes validated analytics tools

🔍 Root Cause

FastAPI
/api/chat

BUSINESS ANSWER
"Evidence-backed actionable decision support"

DuckDB Analytics
High-speed localized SQL execution

EVIDENCE
Structured SQL Result Sets



slide 5 :  


QUICKBITE QSR

Three agents. Three responsibilities.

Agent A — Orchestrator
Question → Plan
Understands user intent and selects the required analytical tools.

Agent B — Investigator
Plan → Evidence
Performs multi-step investigation for complex root-cause questions.

Agent C — Synthesizer
Evidence → Answer
Converts validated analytical evidence into a business explanation.

"Specialized reasoning stages with structured hand-offs."


slide 6 : 

QUICKBITE QSR

Before AI: make the data trustworthy

DATA QUALITY PIPELINE

METRIC DEFINITIONS

Excel Dataset
Raw Source

Schema Validation
Structure check

PK / FK Integrity
Relational constraints

Revenue
SUM(NET_REVENUE)

Orders
COUNT(DISTINCT ORDER_ID)

Calendar Coverage
Zero gaps check

Monetary Validation
Non-negative values

Date Validation
Timestamp sanity

AOV
Revenue / Orders

DuckDB Analytics Engine

"Invalid data → fail fast → don't serve analytics"


slide 7 :  


 QUICKBITE QSR

Root-cause analysis, not just reporting

BUSINESS INQUIRY

DETERMINISTIC EVALUATION PATHWAY

Temporal Sequence
May → June → July Revenue

Investigate Drivers
Isolate primary variables

"Which stores consistently declined from May → June → July, and why?"

Strict Decline Rule
May > June > July

Multidimensional Scan
Channel + SKU + Orders

Stores Identified
9 stores identified

Synthesis Engine
Evidence-backed answers

ANALYSIS INITIATED
Multi-step agent loop scanning performance metrics and query constraints to construct evidence-backed answers.

Status: Completed deterministic scan across 142 locations.

"Going beyond standard telemetry to trace causal patterns in underlying data."



slide 8 : 


QUICKBITE QSR

Designed beyond the demo

1. RELIABILITY
Fail-fast
Fail-fast dataset validation

2. SECURITY
Safe Execution
No arbitrary SQL execution

3. OBSERVABILITY
JSON Logging
Structured JSON logging

4. TRACING
Run Correlator
Request ID + Agent Run ID

5. TESTING
Pytest Framework
Pytest unit + integration tests

6. DEPLOYMENT
CI/CD Pipeline
Multi-stage Docker + GitHub Actions + Render

"Production-grade architecture supporting resilient, deterministic analytics."


slide 9 :  


QUICKBITE QSR

Built for the assignment. Designed for evolution.

TODAY
DuckDB
Excel dataset
Groq LLM
Registered tools
Single Docker

WHY
Simple & Fast
Low overhead
Deterministic
Easy deployment

NEXT
Postgres/ClickHouse
Larger datasets
Query caching
Eval framework
Auth & RBAC
More connectors

"Deliberate engineering trade-offs supporting continuous system evolution."



slide 10 :  


QUICKBITE QSR

AI reasons. Data decides.

01
Natural Language
User asks complex operational questions in plain English.

02
Structured Reasoning
Multi-agent loop decomposes plan into key inquiries.

03
Deterministic Analytics
DuckDB engine validates constraints and profiles data.

04
Evidence
Validated datasets isolate strict temporal or metric trends.

05
Business Decision
Synthesizer engine maps cold evidence to clear explanations.

"QuickBite Agentic Analytics"  •  Karan Devgan

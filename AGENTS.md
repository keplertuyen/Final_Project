# AGENTS.md — Syntheprise AI Agent Governance Constitution for BeautyAI

> **Framework:** Syntheprise Framework v6.0.1 (Human-Governed Agentic Development)  
> **Rule of Precedence:** This document and the specifications in `docs/` and `beauty-ai-planner-prompt.md` are the HIGHEST AUTHORITY for AI Coding Agents.  
> When agent reasoning conflicts with documentation, documentation always wins.

---

## 1. Project Overview

- **Product Name:** BeautyAI — E-commerce & Personalized Skincare Recommendation Platform
- **Data Source:** Sephora Products & Skincare Reviews (8,494 products, 1.1M+ user reviews)
- **Tech Stack:**
  - **Backend:** Python 3.11+ · FastAPI · SQLAlchemy · Pydantic v2
  - **Frontend:** React 18+ · Vite · React Router DOM v7 · CSS Modules · Framer Motion
  - **ML / AI Engines:** scikit-learn (TF-IDF Content-Based), TruncatedSVD (Collaborative Filtering), Apriori Association Rules, Custom Skin-Type Rules (Quiz Engine)
  - **Database:** PostgreSQL (Supabase Cloud) + SQLite/db.json (Local Fallback) + In-RAM DataFrames
  - **Protocol & Integration:** Model Context Protocol (MCP) for AI Agent & Tool Execution
- **Primary Language for UI & Output:** English (UI), Vietnamese (Internal Documentation & Comments)

---

## 2. Inviolable Rules (Core Invariants)

1. **No Single Quotes (`'abc'`) in Markdown Files:** All string literals, descriptions, and comments in `.md` files must use double quotes (`"abc"`) or code formatting (``abc``).
2. **Strict Data Pipeline Preservation (3 Tiers):**
   - Tier 1: `sephora_data/` is strictly Read-Only raw data.
   - Tier 2: `data/cleaned/` is baseline cleaned data. Must maintain in-place column updates (`ingredients`, `highlights`, `rating`) without producing duplicate `_clean` columns.
   - Tier 3: `data/processed/` contains runtime-ready artifacts (`products_ready.csv`, `reviews_user_2plus.csv`, `apriori_rules.csv`) generated via `scripts/transform_data.py`.
3. **Quiz 4-Tier Recommendation Rule:**
   - Tier 1: Filter by exact `tertiary_category`.
   - Tier 2: Skin type matching via `highlights` (+3 pts).
   - Tier 3: Skin concern matching via `highlights` (+2 pts/concern).
   - Tier 4: Filter by `price_range` and sort by Score $\rightarrow$ Rating $\rightarrow$ Loves count.
4. **Hybrid Storage Strategy:**
   - **PostgreSQL (Supabase Cloud):** Transactions, user accounts, cart, wishlist, user reviews.
   - **In-RAM DataFrames:** 8,494 clean products loaded into RAM on startup from `data/processed/products_ready.csv` for sub-millisecond query response.
   - **db.json / SQLite:** Local fallback when cloud database connection is unavailable.
5. **No Breaking API Contracts:** Always verify parameter signatures and JSON payload keys against `docs/api-contract.md` before altering API endpoints.

---

## 3. Monorepo Modular Architecture

```text
Final_Project/
├── AGENTS.md                     # Root AI Agent Constitution (Syntheprise Framework)
├── beauty-ai-planner-prompt.md   # Master Architectural & Execution Blueprint
├── requirements.md               # System Functional & Non-Functional Requirements
├── core-principles.md            # Engineering Principles & Architectural Invariants
├── .syntheprise-quality.yml      # Quality Gate Configuration
│
├── frontend/                     # [FRONTEND] React 18 + Vite User Interface
│   ├── src/pages/                # 12 functional pages (Home, Products, SkinQuiz...)
│   ├── src/components/           # 5 reusable components (Navbar, Footer, ProductCard...)
│   ├── src/context/              # Global state (AppContext, translations)
│   ├── src/services/             # API Client layer (Axios)
│   └── package.json
│
├── backend/                      # [BACKEND] Python FastAPI Service & Database ORM
│   ├── main.py                   # FastAPI Application Entrypoint & CORS
│   ├── database.py               # Hybrid in-RAM DataFrame store & CRUD operations
│   ├── db_sql.py                 # SQLAlchemy ORM schemas (PostgreSQL / Supabase)
│   ├── db.json                   # Offline local JSON fallback store
│   └── routers/                  # 9 modular API route controllers
│
├── mcp/                          # [MCP] Model Context Protocol Server & AI Tools
│   ├── server.py                 # Standard JSON-RPC MCP server entrypoint
│   ├── tools/                    # Modular MCP tools (Catalog, Safety, Recommender)
│   └── README.md                 # Setup guide for AI client integration
│
├── sephora_data/                 # [DATA - TIER 1] Raw Sephora datasets (Kaggle, read-only)
│   ├── product_info.csv          # 8,494 raw products
│   └── reviews_*.csv             # 5 raw review splits (>1.1M rows)
│
├── data/                         # [DATA - TIER 2 & 3] Structured datasets
│   ├── cleaned/                  # TIER 2: Baseline cleaned data for verification & audit
│   │   ├── products_cleaned.csv  # Cleaned products (Bayesian rating, filled nulls)
│   │   └── reviews_cleaned.csv   # Cleaned reviews (deduped, rating [1-5])
│   └── processed/                # TIER 3: Processed runtime data loaded into RAM
│       ├── products_ready.csv    # Flattened text columns for TF-IDF & Quiz
│       ├── reviews_user_2plus.csv# Users with >= 2 reviews for SVD CF training
│       └── apriori_rules.csv     # 15,258 association rules for co-purchase suggestions
│
├── models/                       # [TRAIN MODEL] Machine Learning pipelines & artifacts
│   ├── recommender.py            # Content-Based (TF-IDF), Collaborative (SVD), Apriori
│   ├── ingredient_analyzer.py    # Ingredient safety & rule-based chatbot engine
│   ├── evaluate_models.py        # Quantitative model evaluation (RMSE, Precision@K)
│   └── saved/                    # Serialized model artifacts (.pkl)
│
├── docs/                         # [GOVERNANCE] Authoritative Documentation Core
│   ├── architecture.md           # System Architecture & Storage Strategy
│   ├── api-contract.md           # REST API Endpoint Specifications
│   ├── data-contracts.md         # Database Schema & Data Contracts
│   ├── testing-strategy.md       # Quality Assurance & Model Evaluation Strategy
│   ├── qa-governance.md          # Quality Gates & Rubric Definition of Done
│   ├── design-tokens.md          # UI Typography & Color Tokens
│   ├── roadmap.md                # 4-Phase Master Execution Plan
│   └── _changes/                 # Change Spec & Delta Lifecycle (RFCs)
│
└── scripts/                      # [COMMANDS & HOOKS] Operational & Automation Scripts
    ├── doctor.py                 # Hygiene & Quality Gate Validator
    ├── clean_data.py             # Tier 1 -> Tier 2 data cleaning pipeline
    ├── transform_data.py         # Tier 2 -> Tier 3 data transformation pipeline
    └── train_models.py           # Offline model training runner
```

---

## 4. AI Agent Subsystem Breakdown

To maximize reusability, maintainability, and clarity for autonomous AI Coding Agents, the governance system is structured across 9 modular facets:

### 4.1. Commands (`commands/`)
Operational CLI commands executed by agents or human operators:
- `python scripts/doctor.py --quality-gate`: Runs the comprehensive Syntheprise quality gate.
- `python scripts/transform_data.py --verify`: Transforms Tier 2 data into Tier 3 with comparison verification.
- `python scripts/clean_data.py`: Re-runs the baseline data cleaning pipeline from raw datasets.
- `uvicorn backend.main:app --reload --port 8000`: Starts the FastAPI development backend.
- `cd frontend && npm run dev`: Starts the React development server.

### 4.2. Hooks (`hooks/`)
Pre-execution and pre-commit verification mechanisms:
- **Markdown Quote Invariant Hook:** Scans all `.md` files to ensure no single quotes exist outside of code blocks.
- **Contract Parity Hook:** Confirms that modified API endpoints match signatures in `docs/api-contract.md`.
- **Data Preservation Hook:** Asserts that row counts and schemas in `data/cleaned/` remain intact during transformations.

### 4.3. Plans (`plans/`)
System change management protocol:
- Every architectural adjustment or multi-file refactor requires an RFC or Change Spec under `docs/_changes/CHANGE-<ID>-<name>.md`.
- No mutating actions should occur until the human operator reviews and approves the plan.

### 4.4. Reference (`reference/`)
Immutable sources of technical truth:
- `docs/api-contract.md`: Strict contract for all 9 REST router endpoints.
- `docs/data-contracts.md`: Schema definition for PostgreSQL tables and CSV columns.
- `docs/architecture.md`: Hybrid memory-cloud storage diagram and runtime flow.
- `beauty-ai-planner-prompt.md`: Master architectural blueprint.

### 4.5. Rules (`rule/`)
Core invariants that must never be broken:
- Invariant 1: Markdown quote consistency.
- Invariant 2: Data pipeline preservation across 3 tiers.
- Invariant 3: Recommendation determinism in the 4-tier Skin Quiz.
- Invariant 4: Dual storage model (In-RAM for speed, PostgreSQL for user state).
- Invariant 5: API contract stability.

### 4.6. Skills (`skills/`)
Specialized agent capabilities:
- **Data Engineering Skill:** Robust handling of high-volume CSV cleaning, deduplication, and feature flattening.
- **Recommender Engineering Skill:** Building and tuning TF-IDF, TruncatedSVD, and Apriori rule mining models.
- **Contract Audit Skill:** Verifying cross-layer synchronization between frontend API calls and backend route handlers.
- **Doctor Hygiene Skill:** Resolving linter, code style, and schema violations.

### 4.7. Test (`test/`)
Verification and QA criteria:
- Execution of `docs/testing-strategy.md`.
- Evaluation of ML metrics via `backend/models/evaluate_models.py` (Precision@K, Recall@K, NDCG@K, RMSE, MAE).
- Verification of local fallback persistence when PostgreSQL is disconnected.

### 4.8. Review (`review/`)
Code review and quality gate evaluation:
- Compliance with the Syntheprise Definition of Done in `docs/qa-governance.md`.
- Rubric benchmarking across PASS (40-50), Intermediate (50-60), Credit (70-85), and Distinction (85-100) tiers.

### 4.9. Code AI (`code/`)
AI generation guidelines:
- Always use Python type hints (`Optional`, `List`, `Dict`, `Tuple`).
- Keep frontend presentation components decoupled from API fetch logic (`services/api.js`).
- Never introduce silent `except: pass` exception suppressions.
- Avoid duplicate clean columns (e.g. do not create `col_clean` alongside `col`).

---

## 5. Agent Operating Workflow (Syntheprise Pair Development)

```text
AI drafts. Humans decide. Tests prove. Docs govern.
```

1. **Inspect Before Mutating:** Read authoritative files (`docs/`, `backend/`, `frontend/`, `mcp/`, `beauty-ai-planner-prompt.md`) before making diagnostic hypotheses or writing code.
2. **Empirical Verification:** Never declare success without running build/test validation scripts (e.g., `python scripts/doctor.py --quality-gate` or running unit tests).
3. **Change Control:** For significant feature additions or architectural changes, create a Change Spec under `docs/_changes/CHANGE-<ID>/` and seek user review.

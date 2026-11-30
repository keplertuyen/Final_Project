# Core Engineering Principles & Invariants — BeautyAI

> **Syntheprise Framework v6.0.1** | Immutable Architectural and Development Invariants

---

## 1. Principles of Governance & AI Collaboration

1. **Human Decision Supremacy:** AI agents draft implementations, but human engineers review, approve, and make key technical decisions.
2. **Documentation Governance:** Documentation in `docs/` is the single source of truth. Code must conform to documentation, not vice-versa.
3. **QA-First Verification:** Tests and verification plans must be defined before code implementation.

---

## 2. Technical Invariants

### Invariant 1: Documentation Quote Consistency
- No single quotes (`'abc'`) are allowed in markdown files (`.md`). All strings in documentation must use double quotes (`"abc"`) or code backticks (`` `abc` ``).

### Invariant 2: Data Integrity & In-Place Cleaning
- Cleaned datasets (`products_cleaned.csv` and `reviews_cleaned.csv`) must overwrite target columns in-place rather than creating redundant `_clean` columns.

### Invariant 3: Recommendation Determinism & Scoring
- The Quiz recommendation engine must strictly follow the 4-tier evaluation algorithm:
  - Tier 1: Category filter (`tertiary_category`).
  - Tier 2: Skin type match (+3 pts).
  - Tier 3: Skin concern match (+2 pts per concern).
  - Tier 4: Price range filter & sorting by Score $\rightarrow$ Rating $\rightarrow$ Loves.

### Invariant 4: Dual Storage Model
- Heavy static catalog reads (8,494 products) are served from in-RAM DataFrames for speed.
- Dynamic user state (cart, orders, wishlist) is stored in Supabase PostgreSQL Cloud with local fallback capability.

### Invariant 5: API Contract Stability
- Changes to API endpoints must be documented in `docs/api-contract.md` prior to code modifications.

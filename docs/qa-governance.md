# QA Governance & Quality Gates — BeautyAI

> **Syntheprise Framework v6.0.1** | Quality Governance & Definition of Done

---

## 1. Quality Gates

Syntheprise Quality Gates enforce mandatory health checks for `Final_Project`.

1. **Document Quote Rule Gate:** No single quotes (`'`) allowed in markdown documentation files. All markdown documentation must use double quotes (`"`) or code formatting.
2. **Clean Data Gate:** `data/cleaned/products_cleaned.csv` and `data/cleaned/reviews_cleaned.csv` must exist and match expected column schemas.
3. **ML Model Artifact Gate:** `models/saved/collaborative.pkl` and `models/saved/content_based.pkl` must exist and load without deserialization errors.
4. **Traceability Gate:** All functional requirements in `requirements.md` must map to valid implementation and test entries in `docs/traceability.md`.

---

## 2. Definition of Done (DoD)

A change or feature is considered **Done** when:

1. Code compiles and runs cleanly without runtime crashes.
2. All REST API endpoints return valid JSON matching `docs/api-contract.md`.
3. Quiz and ML recommendation engines produce expected recommendations in test scripts.
4. Documentation files in `docs/` are updated without violating the double-quote rule.
5. Quality Gate script (`python scripts/doctor.py --quality-gate`) passes with 0 errors.

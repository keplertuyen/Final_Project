# CHANGE-001: Apriori Association Rules Integration into Web Application

> **Syntheprise Framework Change Spec**  
> **Status:** Approved / In Progress  
> **Author:** Dev / AI Pair  
> **Date:** 2026-09-14  

---

## 1. Problem Statement & Motivation
The Apriori Data Mining algorithm generated 15,258 association rules (`apriori_rules.csv`). These association rules must be exposed via the FastAPI backend and displayed on the React frontend as "Frequently Bought Together" recommendations to complete Phase 2.

---

## 2. Requirements Delta
- **FR Delta:**
  - Add `FR-02.4`: System shall recommend complementary skincare products based on Apriori association rules when viewing a specific product.
- **API Delta:**
  - `GET /api/recommendations/frequently-bought-together/{product_id}`.

---

## 3. Proposed Design & Changes

### Backend Changes
- **`backend/models/recommender.py`**: Add method `get_apriori_recommendations(product_id, top_n=4)` to query `apriori_rules.csv`.
- **`backend/routers/recommendations.py`**: Expose endpoint `/frequently-bought-together/{product_id}`.

### Frontend Changes
- **`frontend/src/pages/ProductDetail.tsx`**: Add "Frequently Bought Together" section fetching from the new API endpoint.

---

## 4. Test & Verification Plan
- **API Test:** Call `http://localhost:8000/api/recommendations/frequently-bought-together/{product_id}` and verify returned product list with `lift` and `confidence` metrics.
- **UI Test:** Check Product Detail page on React frontend.
- **Quality Gate:** Run `python3 scripts/doctor.py --quality-gate`.

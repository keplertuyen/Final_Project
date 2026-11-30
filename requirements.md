# System Requirements Specification — BeautyAI

> **Syntheprise Framework v6.0.1** | Source of Truth for Requirements

---

## 1. Business Goals & Objectives

- **BG-01:** Provide a personalized beauty product recommendation engine tailored to user skin type, skin concerns, and budget preferences.
- **BG-02:** Process over 8,000 Sephora products and 1.1M+ customer reviews to deliver accurate, data-driven skincare recommendations.
- **BG-03:** Deliver sub-second API response times for product discovery, search, and quiz recommendations.
- **BG-04:** Ensure high system reliability with cloud-first database storage (PostgreSQL) and local fallback mechanisms.

---

## 2. Functional Requirements (FR)

### FR-01: Product Catalog & EDA
- **FR-01.1:** System shall ingest and clean `products.csv` and `reviews.csv` adhering to the 6-step cleaning pipeline in `clean_data.py`.
- **FR-01.2:** System shall provide REST API endpoints to filter products by `brand_name`, `primary_category`, `tertiary_category`, `price_range`, and `rating`.
- **FR-01.3:** System shall search products by ingredient name, keyword, or brand.

### FR-02: AI Recommendation Engine
- **FR-02.1 (Quiz Engine):** System shall evaluate user skin quiz responses (skin type, concerns, target category, budget) using a 4-tier scoring algorithm.
- **FR-02.2 (Content-Based):** System shall generate product-to-product recommendations using TF-IDF vectorization on ingredient and feature lists.
- **FR-02.3 (Collaborative Filtering):** System shall generate user-based recommendations using SVD matrix factorization on customer review ratings.

### FR-03: E-Commerce & User Management
- **FR-03.1:** System shall support user authentication, user profile management, cart operations, wishlist management, and order placement.
- **FR-03.2:** System shall allow registered users to submit new product reviews and ratings.

---

## 3. Non-Functional Requirements (NFR)

- **NFR-01 (Performance):** Product search and quiz recommendation APIs must respond in under 300ms.
- **NFR-02 (Availability):** Local `db.json` / SQLite fallback must maintain catalog availability if Supabase Cloud is unreachable.
- **NFR-03 (Code Quality):** Project hygiene verified via `python scripts/doctor.py --quality-gate`. No markdown single-quote rule violations.
- **NFR-04 (Maintainability):** Monorepo structure must maintain separation of concerns between `backend/`, `frontend/`, `data/`, and `docs/`.

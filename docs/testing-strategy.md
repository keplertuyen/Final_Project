# Testing Strategy — BeautyAI

> **Syntheprise Framework v6.0.1** | Quality Assurance & Verification Strategy

---

## 1. Testing Layers

### Layer 1: Data Pipeline Validation
- **Objective:** Ensure data cleaning script (`backend/clean_data.py`) processes raw CSVs without null artifacts or incorrect schema columns.
- **Verification:** Run `scratch/verify_clean.py` to confirm column list (31 product columns, 18 review columns) and check in-place cleaning integrity.

### Layer 2: Machine Learning & Recommender Model Evaluation
- **Content-Based (TF-IDF):** Verify cosine similarity rankings for target product ingredients.
- **Collaborative Filtering (SVD):** Evaluate RMSE and MAE metrics during `python backend/train_models.py`.
- **Quiz Recommendation Engine:** Run `scratch/test_quiz_recommender.py` to verify that 4-tier filtering correctly matches skin type, concerns, and price bounds.

### Layer 3: Backend API Integration Testing
- **Objective:** Ensure FastAPI endpoints (`/api/products`, `/api/quiz`, `/api/recommendations`, `/api/auth`) respond with correct HTTP status codes and Pydantic schemas.
- **Verification:** Execute Python API test suite or test requests against running server.

### Layer 4: Quality Gate Automation
- **Objective:** Enforce project invariants (documentation quote rules, file structure, clean data presence).
- **Verification:** Run `python scripts/doctor.py --quality-gate`.

---

## 2. Test Execution Commands

```bash
# 1. Run Data Cleaning & Verification
python backend/clean_data.py
python scratch/verify_clean.py

# 2. Retrain & Validate ML Models
python backend/train_models.py

# 3. Test Quiz Recommender Engine
python scratch/test_quiz_recommender.py

# 4. Execute Syntheprise Quality Gate
python scripts/doctor.py --quality-gate
```

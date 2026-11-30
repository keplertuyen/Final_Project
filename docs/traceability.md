# Traceability Matrix — BeautyAI

> **Syntheprise Framework v6.0.1** | End-to-End Requirements Traceability Matrix

| Business Goal | Requirement ID | Component / Module | Implementation Location | Test / Verification Method | Status |
|---|---|---|---|---|---|
| **BG-01** (Personalized Recs) | **FR-02.1** (Quiz Engine) | Backend Router / ML Model | `backend/routers/quiz.py`, `backend/models/recommender.py` | `scratch/test_quiz_recommender.py` | Verified |
| **BG-01** (Personalized Recs) | **FR-02.2** (Content-Based) | ML Model (TF-IDF) | `backend/models/recommender.py` | `backend/train_models.py` | Verified |
| **BG-01** (Personalized Recs) | **FR-02.3** (Collaborative) | ML Model (SVD) | `backend/models/recommender.py` | `backend/train_models.py` | Verified |
| **BG-02** (Sephora Data Pipeline) | **FR-01.1** (Data Cleaning) | Data Pipeline | `backend/clean_data.py` | `scratch/verify_clean.py` | Verified |
| **BG-03** (Sub-second Performance) | **NFR-01** (Response Time) | Backend Main | `backend/main.py`, In-RAM DataFrame | Benchmark Scripts | Verified |
| **BG-04** (Cloud & Fallback DB) | **NFR-02** (Availability) | Database ORM | `backend/database.py` | Integration Tests | Verified |
| **Project Quality** | **NFR-03** (Quality Gate) | Governed Scripts | `scripts/doctor.py` | `python scripts/doctor.py --quality-gate` | Active |

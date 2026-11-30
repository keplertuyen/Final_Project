#!/usr/bin/env python3
"""
Script huấn luyện models và đánh giá — chạy 1 lần để tạo saved models
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

from models.recommender import (
    ContentBasedRecommender, CollaborativeFilteringRecommender,
    HybridRecommender, model_manager
)
import pandas as pd
import numpy as np
import json

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", "models", "saved"))

def train_and_evaluate():
    logger.info("="*60)
    logger.info("BeautyAI — Training & Evaluation")
    logger.info("="*60)
    
    # Load data
    model_manager.load_data()
    products_df = model_manager.products_df
    reviews_df = model_manager.reviews_df
    
    logger.info(f"Products: {len(products_df):,}")
    logger.info(f"Reviews: {len(reviews_df):,}")
    
    # ─── Content-Based ───
    logger.info("\n[1/3] Training Content-Based Filtering...")
    cb = ContentBasedRecommender()
    cb.fit(products_df)
    
    # Test: lấy sản phẩm tương tự
    sample_pid = products_df['product_id'].iloc[0]
    similar = cb.get_similar(sample_pid, top_k=5)
    logger.info(f"  Sample similar products for {products_df['product_name'].iloc[0][:30]}...")
    for p in similar[:3]:
        logger.info(f"    → {p['product_name'][:40]} (sim={p['similarity_score']:.3f})")
    
    cb.save(os.path.join(MODEL_DIR, 'content_based.pkl'))
    logger.info("  Content-Based model saved")
    
    # ─── Collaborative Filtering ───
    logger.info("\n[2/3] Training Collaborative Filtering (SVD)...")
    
    # Train/test split (80/20)
    from sklearn.model_selection import train_test_split
    train_rev, test_rev = train_test_split(reviews_df, test_size=0.2, random_state=42)
    logger.info(f"  Train: {len(train_rev):,} | Test: {len(test_rev):,}")
    
    cf = CollaborativeFilteringRecommender(n_components=50)
    cf.fit(train_rev, products_df)
    
    # Evaluate
    metrics = cf.evaluate(test_rev.sample(min(10000, len(test_rev)), random_state=42))
    logger.info(f"  RMSE: {metrics['rmse']} | MAE: {metrics['mae']} | N_predictions: {metrics['n_predictions']:,}")
    
    cf.save(os.path.join(MODEL_DIR, 'collaborative.pkl'))
    logger.info("  CF model saved")
    
    # ─── Hybrid ───
    logger.info("\n[3/3] Hybrid Model = CB (50%) + CF (50%)")
    
    # ─── Summary Report ───
    report = {
        "content_based": {
            "model": "TF-IDF + Cosine Similarity",
            "features": ["brand_name", "primary_category", "secondary_category", "highlights", "ingredients"],
            "n_products": len(products_df),
            "vocab_size": len(cb.vectorizer.vocabulary_) if hasattr(cb, 'vectorizer') else 0,
        },
        "collaborative_filtering": {
            "model": "Truncated SVD (Matrix Factorization)",
            "n_components": 50,
            "train_reviews": len(train_rev),
            "test_reviews": len(test_rev),
            "metrics": metrics,
            "n_users": len(cf.user_to_idx),
            "n_items": len(cf.item_to_idx),
        },
        "hybrid": {
            "cb_weight": 0.5,
            "cf_weight": 0.5,
        },
    }
    
    os.makedirs(MODEL_DIR, exist_ok=True)
    with open(os.path.join(MODEL_DIR, 'evaluation_report.json'), 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    logger.info("\n" + "="*60)
    logger.info("EVALUATION SUMMARY")
    logger.info("="*60)
    logger.info(f"Content-Based: TF-IDF với {report['content_based']['vocab_size']:,} từ, {len(products_df):,} sản phẩm")
    logger.info(f"CF (SVD):      RMSE={metrics['rmse']}, MAE={metrics['mae']}")
    logger.info(f"Hybrid:        CB weight=0.5, CF weight=0.5")
    logger.info("\nModels saved to backend/models/saved/")
    logger.info("Report saved to backend/models/saved/evaluation_report.json")
    logger.info("="*60)
    
    return report

if __name__ == "__main__":
    os.makedirs(MODEL_DIR, exist_ok=True)
    report = train_and_evaluate()

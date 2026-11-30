"""
BeautyAI Recommendation Models
- Content-Based Filtering (TF-IDF + Cosine Similarity)
- Collaborative Filtering (Matrix Factorization via SVD)
- Hybrid Model (weighted combination)
"""

import os
import pickle
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.decomposition import TruncatedSVD
from scipy.sparse import csr_matrix
from typing import List, Dict, Optional, Tuple
import logging

logger = logging.getLogger(__name__)

DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "data", "cleaned"))
PROCESSED_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "data", "processed"))
MODEL_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "models", "saved"))
os.makedirs(MODEL_DIR, exist_ok=True)


# ─────────────────────────────────────────────
# 1. Content-Based Filtering
# ─────────────────────────────────────────────
class ContentBasedRecommender:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2), stop_words="english")
        self.tfidf_matrix = None
        self.products_df = None
        self.similarity_matrix = None

    def _build_features(self, df: pd.DataFrame) -> pd.Series:
        """Kết hợp các đặc trưng thành text"""
        def safe_str(val):
            if pd.isna(val):
                return ""
            return str(val).lower()

        features = (
            df["brand_name"].apply(safe_str) + " " +
            df["primary_category"].apply(safe_str) + " " +
            df["secondary_category"].apply(safe_str) + " " +
            df["highlights"].apply(safe_str) + " " +
            df["ingredients"].apply(safe_str)
        )
        return features

    def fit(self, products_df: pd.DataFrame):
        self.products_df = products_df.reset_index(drop=True)
        features = self._build_features(self.products_df)
        self.tfidf_matrix = self.vectorizer.fit_transform(features)
        # Tính cosine similarity (chunk để tránh OOM)
        logger.info(f"Content-Based: fitting {len(products_df)} products...")
        # Không tính full similarity matrix để tiết kiệm RAM — tính on-the-fly
        logger.info("Content-Based model fitted successfully")

    def get_similar(self, product_id: str, top_k: int = 10) -> List[Dict]:
        """Trả về top_k sản phẩm tương tự"""
        if self.products_df is None:
            return []
        try:
            idx_list = self.products_df.index[self.products_df["product_id"] == product_id].tolist()
            if not idx_list:
                return []
            idx = idx_list[0]
            product_vec = self.tfidf_matrix[idx]
            sim_scores = cosine_similarity(product_vec, self.tfidf_matrix).flatten()
            # Loại bỏ chính nó
            sim_scores[idx] = -1
            top_indices = sim_scores.argsort()[-top_k:][::-1]
            results = []
            for i in top_indices:
                row = self.products_df.iloc[i]
                results.append({
                    "product_id": row["product_id"],
                    "product_name": row["product_name"],
                    "brand_name": row["brand_name"],
                    "price_usd": float(row["price_usd"]),
                    "rating": float(row["rating"]),
                    "primary_category": row["primary_category"],
                    "similarity_score": float(sim_scores[i]),
                })
            return results
        except Exception as e:
            logger.error(f"Content-based error: {e}")
            return []

    def get_by_skin_type_and_category(
        self,
        skin_type: str,
        category: str,
        budget_max: Optional[float] = None,
        top_k: int = 12,
    ) -> List[Dict]:
        """Gợi ý theo loại da và danh mục"""
        if self.products_df is None:
            return []
        df = self.products_df.copy()
        # Filter category
        if category and category.lower() != "all":
            df = df[df["primary_category"].str.lower() == category.lower()]
        # Filter price
        if budget_max:
            df = df[df["price_usd"] <= budget_max]
        if df.empty:
            df = self.products_df.copy()
        # Score: rating + loves_count normalized
        df = df.copy()
        df["score"] = df["rating"].fillna(0) * 0.6 + (
            df["loves_count"].fillna(0) / df["loves_count"].max() * 5 * 0.4
            if df["loves_count"].max() > 0 else 0
        )
        top = df.nlargest(top_k, "score")
        return top[["product_id", "product_name", "brand_name", "price_usd",
                     "rating", "primary_category", "loves_count"]].to_dict(orient="records")

    def save(self, path: str):
        with open(path, "wb") as f:
            pickle.dump(self, f)

    @staticmethod
    def load(path: str) -> "ContentBasedRecommender":
        with open(path, "rb") as f:
            return pickle.load(f)


# ─────────────────────────────────────────────
# 2. Collaborative Filtering (Matrix Factorization)
# ─────────────────────────────────────────────
class CollaborativeFilteringRecommender:
    def __init__(self, n_components: int = 50):
        self.n_components = n_components
        self.svd = TruncatedSVD(n_components=n_components, random_state=42)
        self.user_factors = None
        self.item_factors = None
        self.user_to_idx: Dict[str, int] = {}
        self.item_to_idx: Dict[str, int] = {}
        self.idx_to_item: Dict[int, str] = {}
        self.products_df = None

    def fit(self, reviews_df: pd.DataFrame, products_df: pd.DataFrame):
        self.products_df = products_df.set_index("product_id")
        logger.info(f"CF: fitting on {len(reviews_df)} reviews...")

        # Sample nếu quá lớn (>2M rows)
        if len(reviews_df) > 1_000_000:
            reviews_df = reviews_df.sample(1_000_000, random_state=42)

        users = reviews_df["author_id"].unique()
        items = reviews_df["product_id"].unique()
        self.user_to_idx = {u: i for i, u in enumerate(users)}
        self.item_to_idx = {p: i for i, p in enumerate(items)}
        self.idx_to_item = {i: p for p, i in self.item_to_idx.items()}

        rows = reviews_df["author_id"].map(self.user_to_idx)
        cols = reviews_df["product_id"].map(self.item_to_idx)
        vals = reviews_df["rating"].astype(float)

        matrix = csr_matrix((vals, (rows, cols)), shape=(len(users), len(items)))
        logger.info(f"CF matrix: {matrix.shape}")

        # SVD decomposition
        n_comp = min(self.n_components, min(matrix.shape) - 1)
        self.svd = TruncatedSVD(n_components=n_comp, random_state=42)
        self.user_factors = self.svd.fit_transform(matrix)
        self.item_factors = self.svd.components_.T
        logger.info("CF model fitted successfully")

    def get_recommendations(self, user_id: str, top_k: int = 10) -> List[Dict]:
        if user_id not in self.user_to_idx or self.user_factors is None:
            return []
        u_idx = self.user_to_idx[user_id]
        scores = self.user_factors[u_idx] @ self.item_factors.T
        top_indices = scores.argsort()[-top_k * 2:][::-1]
        results = []
        for i in top_indices[:top_k]:
            pid = self.idx_to_item.get(i)
            if pid and pid in self.products_df.index:
                row = self.products_df.loc[pid]
                results.append({
                    "product_id": pid,
                    "product_name": row["product_name"],
                    "brand_name": row["brand_name"],
                    "price_usd": float(row["price_usd"]),
                    "rating": float(row["rating"]),
                    "primary_category": row["primary_category"],
                    "cf_score": float(scores[i]),
                })
        return results

    def evaluate(self, test_reviews: pd.DataFrame, k: int = 10) -> Dict:
        """Tính RMSE và Precision@K"""
        from sklearn.metrics import mean_squared_error
        predictions = []
        actuals = []
        for _, row in test_reviews.iterrows():
            uid = row["author_id"]
            pid = row["product_id"]
            if uid in self.user_to_idx and pid in self.item_to_idx:
                u_idx = self.user_to_idx[uid]
                p_idx = self.item_to_idx[pid]
                pred = float(self.user_factors[u_idx] @ self.item_factors[p_idx])
                predictions.append(max(1, min(5, pred)))
                actuals.append(float(row["rating"]))
        if not predictions:
            return {"rmse": None, "mae": None, "n_predictions": 0}
        rmse = np.sqrt(mean_squared_error(actuals, predictions))
        mae = np.mean(np.abs(np.array(actuals) - np.array(predictions)))
        return {"rmse": round(rmse, 4), "mae": round(mae, 4), "n_predictions": len(predictions)}

    def save(self, path: str):
        with open(path, "wb") as f:
            pickle.dump(self, f)

    @staticmethod
    def load(path: str) -> "CollaborativeFilteringRecommender":
        with open(path, "rb") as f:
            return pickle.load(f)


# ─────────────────────────────────────────────
# 3. Hybrid Recommender
# ─────────────────────────────────────────────
class HybridRecommender:
    def __init__(self, cb_weight: float = 0.5, cf_weight: float = 0.5):
        self.cb_weight = cb_weight
        self.cf_weight = cf_weight
        self.cb = ContentBasedRecommender()
        self.cf = CollaborativeFilteringRecommender()
        self.products_df = None

    def fit(self, products_df: pd.DataFrame, reviews_df: pd.DataFrame):
        self.products_df = products_df
        self.cb.fit(products_df)
        self.cf.fit(reviews_df, products_df)

    def get_recommendations(
        self,
        product_id: Optional[str] = None,
        user_id: Optional[str] = None,
        top_k: int = 10,
    ) -> List[Dict]:
        cb_recs = {}
        cf_recs = {}

        if product_id:
            for r in self.cb.get_similar(product_id, top_k=top_k * 2):
                cb_recs[r["product_id"]] = r.get("similarity_score", 0)

        if user_id:
            for r in self.cf.get_recommendations(user_id, top_k=top_k * 2):
                cf_recs[r["product_id"]] = r.get("cf_score", 0)

        # Normalize và kết hợp
        all_pids = set(cb_recs) | set(cf_recs)
        cb_max = max(cb_recs.values()) if cb_recs else 1
        cf_max = max(cf_recs.values()) if cf_recs else 1

        combined = {}
        for pid in all_pids:
            cb_s = (cb_recs.get(pid, 0) / cb_max) * self.cb_weight
            cf_s = (cf_recs.get(pid, 0) / cf_max) * self.cf_weight if cf_max > 0 else 0
            combined[pid] = cb_s + cf_s

        sorted_pids = sorted(combined, key=lambda x: combined[x], reverse=True)[:top_k]

        if self.products_df is None:
            return []

        results = []
        prod_idx = self.products_df.set_index("product_id")
        for pid in sorted_pids:
            if pid in prod_idx.index:
                row = prod_idx.loc[pid]
                results.append({
                    "product_id": pid,
                    "product_name": row["product_name"],
                    "brand_name": row["brand_name"],
                    "price_usd": float(row["price_usd"]),
                    "rating": float(row["rating"]),
                    "primary_category": row["primary_category"],
                    "hybrid_score": round(combined[pid], 4),
                })
        return results

    def save(self, path: str):
        with open(path, "wb") as f:
            pickle.dump(self, f)

    @staticmethod
    def load(path: str) -> "HybridRecommender":
        with open(path, "rb") as f:
            return pickle.load(f)


# ─────────────────────────────────────────────
# 4. Apriori Association Rules Recommender
# ─────────────────────────────────────────────
class AprioriRecommender:
    def __init__(self):
        self.rules_df: Optional[pd.DataFrame] = None
        self.products_df: Optional[pd.DataFrame] = None

    def load_rules(self, rules_path: str, products_df: pd.DataFrame):
        self.products_df = products_df
        if os.path.exists(rules_path):
            self.rules_df = pd.read_csv(rules_path, low_memory=False)
            logger.info(f"Loaded Apriori rules: {len(self.rules_df)} rules")

    def get_frequently_bought_together(self, product_id: str, top_k: int = 4) -> List[Dict]:
        if self.rules_df is None or self.rules_df.empty:
            return []
        
        ant_col = "antecedent" if "antecedent" in self.rules_df.columns else "antecedent_id"
        con_col = "consequent" if "consequent" in self.rules_df.columns else "consequent_id"
        
        matched_rules = self.rules_df[self.rules_df[ant_col] == product_id]
        if matched_rules.empty:
            return []
        
        sorted_rules = matched_rules.sort_values(by="lift", ascending=False).head(top_k)
        
        results = []
        prod_idx = self.products_df.set_index("product_id") if self.products_df is not None else None
        
        for _, row in sorted_rules.iterrows():
            cid = str(row[con_col])
            rec_item = {
                "product_id": cid,
                "confidence": float(row.get("confidence", 0)),
                "lift": float(row.get("lift", 0)),
                "support": float(row.get("support", 0)),
            }
            if prod_idx is not None and cid in prod_idx.index:
                p_row = prod_idx.loc[cid]
                if isinstance(p_row, pd.DataFrame):
                    p_row = p_row.iloc[0]
                rec_item.update({
                    "product_name": str(p_row.get("product_name", "")),
                    "brand_name": str(p_row.get("brand_name", "")),
                    "price_usd": float(p_row.get("price_usd", 0)),
                    "rating": float(p_row.get("rating", 0)),
                    "primary_category": str(p_row.get("primary_category", "")),
                })
            else:
                rec_item.update({
                    "product_name": str(row.get("consequent_name", cid)),
                    "brand_name": "",
                    "price_usd": 0.0,
                    "rating": 0.0,
                    "primary_category": "",
                })
            results.append(rec_item)
            
        return results


# ─────────────────────────────────────────────
# 5. Model Manager (singleton)
# ─────────────────────────────────────────────
class ModelManager:
    _instance = None
    cb_model: Optional[ContentBasedRecommender] = None
    cf_model: Optional[CollaborativeFilteringRecommender] = None
    apriori_model: Optional[AprioriRecommender] = None
    hybrid_model: Optional[HybridRecommender] = None
    products_df: Optional[pd.DataFrame] = None
    reviews_df: Optional[pd.DataFrame] = None

    @classmethod
    def get_instance(cls) -> "ModelManager":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def load_data(self):
        ready_prod_path = os.path.join(PROCESSED_DIR, "products_ready.csv")
        clean_prod_path = os.path.join(DATA_DIR, "products_cleaned.csv")
        prod_path = ready_prod_path if os.path.exists(ready_prod_path) else clean_prod_path

        ready_rev_path = os.path.join(PROCESSED_DIR, "reviews_user_2plus.csv")
        clean_rev_path = os.path.join(DATA_DIR, "reviews_cleaned.csv")
        rev_path = ready_rev_path if os.path.exists(ready_rev_path) else clean_rev_path

        if os.path.exists(prod_path):
            self.products_df = pd.read_csv(prod_path, low_memory=False)
            logger.info(f"Loaded products from {os.path.basename(prod_path)}: {len(self.products_df)}")
        else:
            raw_path = os.path.join(DATA_DIR, "..", "..", "sephora_data", "product_info.csv")
            if os.path.exists(raw_path):
                self.products_df = pd.read_csv(raw_path, low_memory=False)
                for col in ["ingredients", "highlights"]:
                    if col not in self.products_df.columns:
                        self.products_df[col] = ""
                logger.warning("Using raw products data (not cleaned)")

        if os.path.exists(rev_path):
            self.reviews_df = pd.read_csv(rev_path, low_memory=False)
            logger.info(f"Loaded reviews from {os.path.basename(rev_path)}: {len(self.reviews_df)}")

        # Load Apriori Rules (ưu tiên Tầng 3 data/processed/apriori_rules.csv)
        ready_apriori_path = os.path.join(PROCESSED_DIR, "apriori_rules.csv")
        clean_apriori_path = os.path.join(DATA_DIR, "apriori_rules.csv")
        apriori_rules_path = ready_apriori_path if os.path.exists(ready_apriori_path) else clean_apriori_path
        if os.path.exists(apriori_rules_path) and self.products_df is not None:
            self.apriori_model = AprioriRecommender()
            self.apriori_model.load_rules(apriori_rules_path, self.products_df)

    def train_models(self):
        if self.products_df is None:
            self.load_data()
        if self.products_df is None:
            logger.error("No products data available")
            return

        cb_path = os.path.join(MODEL_DIR, "content_based.pkl")
        cf_path = os.path.join(MODEL_DIR, "collaborative.pkl")

        # Content-Based
        logger.info("Training Content-Based model...")
        self.cb_model = ContentBasedRecommender()
        self.cb_model.fit(self.products_df)
        self.cb_model.save(cb_path)

        # Collaborative Filtering
        if self.reviews_df is not None:
            logger.info("Training CF model...")
            self.cf_model = CollaborativeFilteringRecommender(n_components=50)
            self.cf_model.fit(self.reviews_df, self.products_df)
            self.cf_model.save(cf_path)

        # Hybrid
        self.hybrid_model = HybridRecommender(cb_weight=0.5, cf_weight=0.5)
        self.hybrid_model.cb = self.cb_model
        self.hybrid_model.cf = self.cf_model if self.cf_model else CollaborativeFilteringRecommender()
        self.hybrid_model.products_df = self.products_df
        logger.info("All models trained successfully")

    def load_models(self):
        cb_path = os.path.join(MODEL_DIR, "content_based.pkl")
        cf_path = os.path.join(MODEL_DIR, "collaborative.pkl")

        if os.path.exists(cb_path):
            self.cb_model = ContentBasedRecommender.load(cb_path)
            logger.info("Loaded CB model from disk")
        if os.path.exists(cf_path):
            self.cf_model = CollaborativeFilteringRecommender.load(cf_path)
            logger.info("Loaded CF model from disk")

        if self.products_df is None:
            self.load_data()

        if self.cb_model is None:
            logger.info("No saved models found, training now...")
            self.train_models()

    def get_cb(self) -> Optional[ContentBasedRecommender]:
        return self.cb_model

    def get_cf(self) -> Optional[CollaborativeFilteringRecommender]:
        return self.cf_model

    def get_apriori(self) -> Optional[AprioriRecommender]:
        return self.apriori_model


model_manager = ModelManager.get_instance()


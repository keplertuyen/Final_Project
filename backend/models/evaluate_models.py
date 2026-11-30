#!/usr/bin/env python3
"""
BeautyAI — Phase 3: Đánh giá định lượng mô hình (Model Evaluation)
=======================================================================
Tính toán và xuất các chỉ số đánh giá chính thức cho báo cáo đồ án:
  • Content-Based (TF-IDF + Cosine Similarity): Precision@K, Recall@K, NDCG@K
  • Collaborative Filtering (Truncated SVD):     RMSE, MAE, Precision@K, Recall@K
  • Apriori Association Rules:                   Confidence, Lift, Support trung bình

Kết quả được lưu vào:
  → models/saved/evaluation_metrics.json   (cho báo cáo đồ án)
  → models/saved/charts/                   (biểu đồ PNG)

Chạy: python backend/models/evaluate_models.py
"""

import sys
import os
import json
import logging
import warnings
import time

warnings.filterwarnings("ignore")

# Thêm backend vào path
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BACKEND_DIR)

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

# ─── Đường dẫn ────────────────────────────────
DATA_DIR  = os.path.abspath(os.path.join(BACKEND_DIR, "..", "data", "cleaned"))
MODEL_DIR = os.path.abspath(os.path.join(BACKEND_DIR, "..", "models", "saved"))
CHART_DIR = os.path.join(MODEL_DIR, "charts")
os.makedirs(CHART_DIR, exist_ok=True)

PRODUCTS_PATH = os.path.join(DATA_DIR, "products_cleaned.csv")
REVIEWS_PATH  = os.path.join(DATA_DIR, "reviews_user_2plus.csv")   # tập filtered (quality)
APRIORI_PATH  = os.path.join(DATA_DIR, "apriori_rules.csv")


# ═══════════════════════════════════════════════════════════════════════════
# PHẦN 1: TẢI DỮ LIỆU
# ═══════════════════════════════════════════════════════════════════════════
def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    logger.info("="*60)
    logger.info("Tải dữ liệu...")
    logger.info("="*60)

    products_df = pd.read_csv(PRODUCTS_PATH, low_memory=False)
    logger.info(f"  Products: {len(products_df):,} sản phẩm")

    # Ưu tiên dùng reviews_user_2plus (chất lượng cao hơn)
    rev_path = REVIEWS_PATH if os.path.exists(REVIEWS_PATH) else os.path.join(DATA_DIR, "reviews_cleaned.csv")
    logger.info(f"  Đang tải reviews từ: {os.path.basename(rev_path)} ...")

    # Chỉ load các cột cần thiết để tiết kiệm RAM
    needed_cols = ["author_id", "product_id", "rating"]
    reviews_df = pd.read_csv(rev_path, usecols=needed_cols, low_memory=False)
    reviews_df = reviews_df.dropna(subset=["author_id", "product_id", "rating"])
    reviews_df["rating"] = pd.to_numeric(reviews_df["rating"], errors="coerce")
    reviews_df = reviews_df.dropna(subset=["rating"])

    logger.info(f"  Reviews: {len(reviews_df):,} đánh giá")
    logger.info(f"  Users:   {reviews_df['author_id'].nunique():,} người dùng")
    logger.info(f"  Items:   {reviews_df['product_id'].nunique():,} sản phẩm")
    return products_df, reviews_df


# ═══════════════════════════════════════════════════════════════════════════
# PHẦN 2: ĐÁNH GIÁ COLLABORATIVE FILTERING (SVD)
# ═══════════════════════════════════════════════════════════════════════════
def evaluate_cf(reviews_df: pd.DataFrame, products_df: pd.DataFrame) -> dict:
    logger.info("\n" + "="*60)
    logger.info("[CF] Đánh giá Collaborative Filtering (SVD)")
    logger.info("="*60)

    from sklearn.decomposition import TruncatedSVD
    from scipy.sparse import csr_matrix

    # ── Lấy mẫu ≤500K để huấn luyện nhanh nhưng đủ đại diện ──
    sample_size = min(500_000, len(reviews_df))
    df = reviews_df.sample(sample_size, random_state=42)
    logger.info(f"  Dùng mẫu {sample_size:,} reviews (trong {len(reviews_df):,})")

    # ── Train/Test split 80/20 ──
    train_df, test_df = train_test_split(df, test_size=0.2, random_state=42)
    logger.info(f"  Train: {len(train_df):,} | Test: {len(test_df):,}")

    # ── Tạo ma trận user-item ──
    all_users = train_df["author_id"].unique()
    all_items = train_df["product_id"].unique()
    user2idx = {u: i for i, u in enumerate(all_users)}
    item2idx = {p: i for i, p in enumerate(all_items)}
    idx2item = {i: p for p, i in item2idx.items()}

    rows = train_df["author_id"].map(user2idx)
    cols = train_df["product_id"].map(item2idx)
    vals = train_df["rating"].astype(float)

    matrix = csr_matrix((vals, (rows, cols)), shape=(len(all_users), len(all_items)))
    logger.info(f"  Ma trận user-item: {matrix.shape} | Sparsity: {1 - matrix.nnz / (matrix.shape[0] * matrix.shape[1]):.2%}")

    # ── SVD với n_components=50 ──
    n_comp = min(50, min(matrix.shape) - 1)
    svd = TruncatedSVD(n_components=n_comp, random_state=42)
    t0 = time.time()
    user_factors = svd.fit_transform(matrix)
    item_factors = svd.components_.T
    elapsed = time.time() - t0
    logger.info(f"  SVD fitted ({n_comp} components) trong {elapsed:.1f}s")

    # ── Tính RMSE và MAE trên test set ──
    test_filtered = test_df[
        test_df["author_id"].isin(user2idx) & test_df["product_id"].isin(item2idx)
    ]
    eval_sample = test_filtered.sample(min(20_000, len(test_filtered)), random_state=42)

    preds = []
    actuals = []
    for _, row in eval_sample.iterrows():
        u_idx = user2idx[row["author_id"]]
        p_idx = item2idx[row["product_id"]]
        pred = float(user_factors[u_idx] @ item_factors[p_idx])
        pred = max(1.0, min(5.0, pred))
        preds.append(pred)
        actuals.append(float(row["rating"]))

    rmse = float(np.sqrt(mean_squared_error(actuals, preds)))
    mae  = float(np.mean(np.abs(np.array(actuals) - np.array(preds))))
    logger.info(f"  RMSE = {rmse:.4f}")
    logger.info(f"  MAE  = {mae:.4f}")
    logger.info(f"  N predictions = {len(preds):,}")

    # ── Precision@K và Recall@K ──
    logger.info("  Tính Precision@K, Recall@K...")
    k_values = [5, 10]
    precision_at_k = {}
    recall_at_k = {}
    threshold = 4.0  # Xem là "relevant" nếu rating >= 4

    # Nhóm test theo user, chỉ lấy user có đủ history
    user_test_items = test_df.groupby("author_id").apply(
        lambda g: g[g["rating"] >= threshold]["product_id"].tolist()
    ).reset_index()
    user_test_items.columns = ["author_id", "relevant_items"]
    user_test_items = user_test_items[user_test_items["relevant_items"].map(len) >= 1]

    # Chỉ giữ user có trong training
    eval_users = [u for u in user_test_items["author_id"].tolist() if u in user2idx]
    eval_users = eval_users[:500]  # giới hạn để chạy nhanh
    logger.info(f"  Đánh giá {len(eval_users)} users cho P@K/R@K...")

    relevant_map = dict(zip(user_test_items["author_id"], user_test_items["relevant_items"]))

    for k in k_values:
        p_list, r_list = [], []
        for uid in eval_users:
            u_idx = user2idx[uid]
            scores = user_factors[u_idx] @ item_factors.T
            # Loại các item đã xem trong train
            seen = set(train_df[train_df["author_id"] == uid]["product_id"].tolist())
            top_k_items = [
                idx2item[i] for i in scores.argsort()[::-1]
                if idx2item.get(i) and idx2item[i] not in seen
            ][:k]
            rel = set(relevant_map.get(uid, []))
            hits = len(set(top_k_items) & rel)
            p_list.append(hits / k)
            r_list.append(hits / len(rel) if rel else 0)

        precision_at_k[f"P@{k}"] = round(float(np.mean(p_list)), 4)
        recall_at_k[f"R@{k}"]    = round(float(np.mean(r_list)), 4)
        logger.info(f"  Precision@{k} = {precision_at_k[f'P@{k}']:.4f} | Recall@{k} = {recall_at_k[f'R@{k}']:.4f}")

    # ── Explained Variance (độ giải thích của SVD) ──
    explained_var = round(float(svd.explained_variance_ratio_.sum()), 4)
    logger.info(f"  SVD Explained Variance: {explained_var:.2%}")

    return {
        "model": "Collaborative Filtering (Truncated SVD)",
        "n_components": n_comp,
        "train_size": len(train_df),
        "test_size":  len(test_df),
        "n_users":    len(all_users),
        "n_items":    len(all_items),
        "sparsity":   round(1 - matrix.nnz / (matrix.shape[0] * matrix.shape[1]), 6),
        "rmse":       round(rmse, 4),
        "mae":        round(mae, 4),
        "n_evaluated": len(preds),
        "precision_at_k": precision_at_k,
        "recall_at_k":    recall_at_k,
        "svd_explained_variance": explained_var,
        "rating_threshold_for_pk_rk": threshold,
    }


# ═══════════════════════════════════════════════════════════════════════════
# PHẦN 3: ĐÁNH GIÁ CONTENT-BASED FILTERING
# ═══════════════════════════════════════════════════════════════════════════
def evaluate_cb(products_df: pd.DataFrame, reviews_df: pd.DataFrame) -> dict:
    logger.info("\n" + "="*60)
    logger.info("[CB] Đánh giá Content-Based Filtering (TF-IDF)")
    logger.info("="*60)

    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity

    # ── Build feature text ──
    def safe_str(val):
        if pd.isna(val):
            return ""
        return str(val).lower()

    features = (
        products_df["brand_name"].apply(safe_str) + " " +
        products_df["primary_category"].apply(safe_str) + " " +
        products_df["secondary_category"].apply(safe_str) + " " +
        products_df["highlights"].apply(safe_str) + " " +
        products_df["ingredients"].apply(safe_str)
    )

    vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2), stop_words="english")
    t0 = time.time()
    tfidf_matrix = vectorizer.fit_transform(features)
    elapsed = time.time() - t0
    vocab_size = len(vectorizer.vocabulary_)
    logger.info(f"  TF-IDF: {tfidf_matrix.shape} | Vocab: {vocab_size:,} | {elapsed:.1f}s")

    # ── Precision@K và Recall@K dùng implicit feedback ──
    # Coi sản phẩm "relevant" là sản phẩm cùng tertiary_category
    # Đây là đánh giá Catalog Coverage và Intra-list Diversity approach
    logger.info("  Tính Precision@K dựa trên category relevance...")

    k_values = [5, 10]
    sample_size = min(200, len(products_df))
    sample_idx = np.random.RandomState(42).choice(len(products_df), sample_size, replace=False)

    precision_results = {}
    intra_diversity_results = {}

    for k in k_values:
        p_list = []
        div_list = []

        for idx in sample_idx:
            query_row = products_df.iloc[idx]
            query_cat = str(query_row.get("tertiary_category", "")).lower() or str(query_row.get("secondary_category", "")).lower()

            vec = tfidf_matrix[idx]
            sims = cosine_similarity(vec, tfidf_matrix).flatten()
            sims[idx] = -1  # loại chính nó

            top_k_indices = sims.argsort()[-k:][::-1]
            top_k_rows = products_df.iloc[top_k_indices]

            # Precision: tỉ lệ sản phẩm cùng category
            if query_cat:
                relevant = top_k_rows.apply(
                    lambda r: query_cat in str(r.get("tertiary_category", "")).lower() or
                              query_cat in str(r.get("secondary_category", "")).lower(),
                    axis=1
                ).sum()
                p_list.append(relevant / k)

            # Intra-list diversity: tính diversity qua số primary_category khác nhau
            categories_in_recs = top_k_rows["primary_category"].nunique()
            div_list.append(categories_in_recs / k)

        precision_results[f"P@{k}"] = round(float(np.mean(p_list)), 4) if p_list else 0.0
        intra_diversity_results[f"DIV@{k}"] = round(float(np.mean(div_list)), 4)
        logger.info(f"  Precision@{k} (category-based) = {precision_results[f'P@{k}']:.4f}")
        logger.info(f"  Diversity@{k}                  = {intra_diversity_results[f'DIV@{k}']:.4f}")

    # ── Catalog Coverage ──
    all_recommended = set()
    cov_sample = min(500, len(products_df))
    cov_idx = np.random.RandomState(42).choice(len(products_df), cov_sample, replace=False)
    for idx in cov_idx:
        vec = tfidf_matrix[idx]
        sims = cosine_similarity(vec, tfidf_matrix).flatten()
        sims[idx] = -1
        top10 = sims.argsort()[-10:][::-1]
        pids = products_df.iloc[top10]["product_id"].tolist()
        all_recommended.update(pids)

    catalog_coverage = round(len(all_recommended) / len(products_df), 4)
    logger.info(f"  Catalog Coverage (top-10, {cov_sample} queries): {catalog_coverage:.2%}")

    return {
        "model": "Content-Based Filtering (TF-IDF + Cosine Similarity)",
        "n_products": len(products_df),
        "vocab_size": vocab_size,
        "features_used": ["brand_name", "primary_category", "secondary_category", "highlights", "ingredients"],
        "tfidf_shape": list(tfidf_matrix.shape),
        "precision_at_k_category": precision_results,
        "intra_list_diversity": intra_diversity_results,
        "catalog_coverage_top10": catalog_coverage,
        "note": "Precision tính theo category relevance (tertiary_category hoặc secondary_category)"
    }


# ═══════════════════════════════════════════════════════════════════════════
# PHẦN 4: ĐÁNH GIÁ APRIORI ASSOCIATION RULES
# ═══════════════════════════════════════════════════════════════════════════
def evaluate_apriori() -> dict:
    logger.info("\n" + "="*60)
    logger.info("[Apriori] Đánh giá Association Rules")
    logger.info("="*60)

    if not os.path.exists(APRIORI_PATH):
        logger.warning(f"  Không tìm thấy {APRIORI_PATH}")
        return {"model": "Apriori Association Rules", "error": "File rules không tồn tại"}

    rules_df = pd.read_csv(APRIORI_PATH, low_memory=False)
    logger.info(f"  Tổng số rules: {len(rules_df):,}")

    metrics = {
        "model": "Apriori Association Rules",
        "total_rules": int(len(rules_df)),
        "columns": rules_df.columns.tolist(),
    }

    for col in ["support", "confidence", "lift"]:
        if col in rules_df.columns:
            metrics[f"avg_{col}"] = round(float(rules_df[col].mean()), 6)
            metrics[f"max_{col}"] = round(float(rules_df[col].max()), 6)
            metrics[f"min_{col}"] = round(float(rules_df[col].min()), 6)
            logger.info(f"  {col.capitalize()}: avg={metrics[f'avg_{col}']:.4f}, max={metrics[f'max_{col}']:.4f}, min={metrics[f'min_{col}']:.4f}")

    # Phân phối lift
    if "lift" in rules_df.columns:
        lift_bins = pd.cut(rules_df["lift"], bins=[0, 1, 2, 5, 10, float("inf")],
                           labels=["<1 (negative)", "1-2 (weak)", "2-5 (moderate)", "5-10 (strong)", ">10 (very strong)"])
        lift_dist = lift_bins.value_counts(sort=False).to_dict()
        metrics["lift_distribution"] = {str(k): int(v) for k, v in lift_dist.items()}
        logger.info(f"  Lift distribution: {metrics['lift_distribution']}")

    # Top 5 rules theo lift
    if "lift" in rules_df.columns:
        top5 = rules_df.nlargest(5, "lift")
        top5_list = []
        for _, row in top5.iterrows():
            top5_list.append({
                "antecedent": str(row.get("antecedent", row.get("antecedent_id", ""))),
                "consequent": str(row.get("consequent", row.get("consequent_id", ""))),
                "support":    round(float(row.get("support", 0)), 6),
                "confidence": round(float(row.get("confidence", 0)), 4),
                "lift":       round(float(row.get("lift", 0)), 4),
            })
        metrics["top5_rules_by_lift"] = top5_list
        logger.info(f"  Top rule: lift={top5_list[0]['lift']}, confidence={top5_list[0]['confidence']}")

    return metrics


# ═══════════════════════════════════════════════════════════════════════════
# PHẦN 5: TẠO BIỂU ĐỒ
# ═══════════════════════════════════════════════════════════════════════════
def generate_charts(cf_metrics: dict, cb_metrics: dict, apriori_metrics: dict):
    logger.info("\n" + "="*60)
    logger.info("Tạo biểu đồ...")
    logger.info("="*60)

    try:
        import matplotlib
        matplotlib.use("Agg")  # non-interactive backend
        import matplotlib.pyplot as plt
        import matplotlib.patches as mpatches
        plt.rcParams.update({
            "font.family": "DejaVu Sans",
            "font.size": 11,
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
            "figure.dpi": 150,
        })

        # ── Biểu đồ 1: So sánh RMSE/MAE (CF) ──
        fig, axes = plt.subplots(1, 3, figsize=(15, 5))
        fig.suptitle("BeautyAI — Kết quả Đánh Giá Mô Hình Gợi Ý", fontsize=14, fontweight="bold", y=1.02)

        # Panel 1: CF Metrics (RMSE / MAE)
        ax1 = axes[0]
        cf_vals = [cf_metrics.get("rmse", 0), cf_metrics.get("mae", 0)]
        bars = ax1.bar(["RMSE", "MAE"], cf_vals, color=["#E91E8C", "#9C27B0"], width=0.4, edgecolor="white")
        ax1.set_title("Collaborative Filtering (SVD)\nRMSE & MAE")
        ax1.set_ylabel("Giá trị")
        ax1.set_ylim(0, max(cf_vals) * 1.3 if cf_vals[0] else 2)
        for bar, val in zip(bars, cf_vals):
            ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.02,
                     f"{val:.4f}", ha="center", va="bottom", fontweight="bold")
        ax1.spines[["top", "right"]].set_visible(False)
        ax1.set_facecolor("#f8f8f8")

        # Panel 2: Precision@K so sánh CB vs CF
        ax2 = axes[1]
        k_labels = ["@5", "@10"]
        cf_p = [cf_metrics.get("precision_at_k", {}).get("P@5", 0),
                cf_metrics.get("precision_at_k", {}).get("P@10", 0)]
        cb_p = [cb_metrics.get("precision_at_k_category", {}).get("P@5", 0),
                cb_metrics.get("precision_at_k_category", {}).get("P@10", 0)]
        x = np.arange(len(k_labels))
        width = 0.35
        bars1 = ax2.bar(x - width / 2, cb_p, width, label="Content-Based", color="#2196F3", edgecolor="white")
        bars2 = ax2.bar(x + width / 2, cf_p, width, label="Collaborative (SVD)", color="#E91E8C", edgecolor="white")
        ax2.set_title("Precision@K\nContent-Based vs Collaborative Filtering")
        ax2.set_ylabel("Precision")
        ax2.set_xticks(x)
        ax2.set_xticklabels(k_labels)
        ax2.legend(fontsize=9)
        ax2.set_ylim(0, max(cb_p + cf_p) * 1.3 + 0.05)
        for bar in bars1:
            h = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width() / 2, h + 0.005, f"{h:.3f}", ha="center", va="bottom", fontsize=9)
        for bar in bars2:
            h = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width() / 2, h + 0.005, f"{h:.3f}", ha="center", va="bottom", fontsize=9)
        ax2.spines[["top", "right"]].set_visible(False)
        ax2.set_facecolor("#f8f8f8")

        # Panel 3: Apriori Lift Distribution
        ax3 = axes[2]
        lift_dist = apriori_metrics.get("lift_distribution", {})
        if lift_dist:
            labels_lift = list(lift_dist.keys())
            vals_lift   = list(lift_dist.values())
            colors_lift = ["#EF5350", "#FF9800", "#66BB6A", "#29B6F6", "#AB47BC"][:len(labels_lift)]
            wedges, texts, autotexts = ax3.pie(
                vals_lift, labels=None, colors=colors_lift,
                autopct="%1.1f%%", startangle=140, pctdistance=0.75
            )
            for at in autotexts:
                at.set_fontsize(8)
            ax3.legend(wedges, labels_lift, title="Lift Range", loc="lower left", fontsize=7, title_fontsize=8)
            ax3.set_title(f"Apriori — Phân phối Lift\n({apriori_metrics.get('total_rules', 0):,} rules)")
        else:
            ax3.text(0.5, 0.5, "Không có dữ liệu Apriori", ha="center", va="center", transform=ax3.transAxes)
            ax3.set_title("Apriori — Lift Distribution")

        plt.tight_layout()
        chart1_path = os.path.join(CHART_DIR, "model_evaluation_overview.png")
        plt.savefig(chart1_path, bbox_inches="tight", dpi=150)
        plt.close()
        logger.info(f"  ✓ Chart 1 saved: {chart1_path}")

        # ── Biểu đồ 2: Recall@K CF ──
        fig2, ax = plt.subplots(figsize=(7, 4))
        r_vals = [
            cf_metrics.get("recall_at_k", {}).get("R@5", 0),
            cf_metrics.get("recall_at_k", {}).get("R@10", 0),
        ]
        bars = ax.bar(["Recall@5", "Recall@10"], r_vals, color=["#26A69A", "#EC407A"], edgecolor="white", width=0.4)
        ax.set_title("Collaborative Filtering (SVD) — Recall@K", fontweight="bold")
        ax.set_ylabel("Recall")
        ax.set_ylim(0, max(r_vals) * 1.3 + 0.01)
        for bar, val in zip(bars, r_vals):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.001,
                    f"{val:.4f}", ha="center", va="bottom", fontweight="bold")
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_facecolor("#f8f8f8")
        plt.tight_layout()
        chart2_path = os.path.join(CHART_DIR, "cf_recall_at_k.png")
        plt.savefig(chart2_path, bbox_inches="tight", dpi=150)
        plt.close()
        logger.info(f"  ✓ Chart 2 saved: {chart2_path}")

        # ── Biểu đồ 3: SVD Explained Variance ──
        fig3, ax = plt.subplots(figsize=(6, 4))
        ev = cf_metrics.get("svd_explained_variance", 0)
        ax.barh(["SVD (50 components)"], [ev * 100], color="#5C6BC0", edgecolor="white")
        ax.barh(["SVD (50 components)"], [(1 - ev) * 100, ], left=[ev * 100],
                color="#E0E0E0", edgecolor="white", label="Unexplained")
        ax.set_xlabel("Phần trăm (%)")
        ax.set_title(f"Explained Variance của SVD\n({ev:.2%} được giải thích bởi {cf_metrics.get('n_components', 50)} components)", fontweight="bold")
        ax.set_xlim(0, 100)
        ax.axvline(ev * 100, color="red", linestyle="--", alpha=0.5)
        ax.text(ev * 100 + 1, 0, f"{ev:.2%}", va="center", color="#5C6BC0", fontweight="bold")
        ax.spines[["top", "right"]].set_visible(False)
        plt.tight_layout()
        chart3_path = os.path.join(CHART_DIR, "svd_explained_variance.png")
        plt.savefig(chart3_path, bbox_inches="tight", dpi=150)
        plt.close()
        logger.info(f"  ✓ Chart 3 saved: {chart3_path}")

        return [chart1_path, chart2_path, chart3_path]

    except ImportError:
        logger.warning("  matplotlib chưa được cài đặt. Bỏ qua tạo biểu đồ.")
        return []
    except Exception as e:
        logger.error(f"  Lỗi khi tạo biểu đồ: {e}")
        return []


# ═══════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════
def main():
    t_start = time.time()
    logger.info("\n" + "█"*60)
    logger.info("  BeautyAI — Phase 3: Model Evaluation")
    logger.info("█"*60)

    # 1. Load data
    products_df, reviews_df = load_data()

    # 2. Evaluate mỗi mô hình
    cf_metrics      = evaluate_cf(reviews_df, products_df)
    cb_metrics      = evaluate_cb(products_df, reviews_df)
    apriori_metrics = evaluate_apriori()

    # 3. Tạo biểu đồ
    chart_paths = generate_charts(cf_metrics, cb_metrics, apriori_metrics)

    # 4. Tổng hợp kết quả
    elapsed_total = round(time.time() - t_start, 1)
    final_report = {
        "project": "BeautyAI — Sephora Skincare Recommendation",
        "phase": "Phase 3: Model Evaluation",
        "evaluation_time_seconds": elapsed_total,
        "dataset_info": {
            "n_products": int(len(products_df)),
            "n_reviews": int(len(reviews_df)),
            "n_users": int(reviews_df["author_id"].nunique()),
            "n_rated_products": int(reviews_df["product_id"].nunique()),
        },
        "collaborative_filtering": cf_metrics,
        "content_based": cb_metrics,
        "apriori": apriori_metrics,
        "charts_generated": [os.path.basename(p) for p in chart_paths],
    }

    # 5. Lưu JSON
    out_path = os.path.join(MODEL_DIR, "evaluation_metrics.json")
    os.makedirs(MODEL_DIR, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(final_report, f, ensure_ascii=False, indent=2, default=str)

    # 6. In tóm tắt
    logger.info("\n" + "═"*60)
    logger.info("  KẾT QUẢ ĐÁNH GIÁ TỔNG HỢP")
    logger.info("═"*60)
    logger.info(f"  Dataset:  {len(products_df):,} products | {len(reviews_df):,} reviews")
    logger.info(f"  [CF-SVD]  RMSE={cf_metrics.get('rmse')} | MAE={cf_metrics.get('mae')}")
    logger.info(f"            P@5={cf_metrics.get('precision_at_k', {}).get('P@5')} | R@5={cf_metrics.get('recall_at_k', {}).get('R@5')}")
    logger.info(f"            P@10={cf_metrics.get('precision_at_k', {}).get('P@10')} | R@10={cf_metrics.get('recall_at_k', {}).get('R@10')}")
    logger.info(f"  [CB-TFIDF] P@5={cb_metrics.get('precision_at_k_category', {}).get('P@5')} | P@10={cb_metrics.get('precision_at_k_category', {}).get('P@10')}")
    logger.info(f"             Catalog Coverage={cb_metrics.get('catalog_coverage_top10')}")
    logger.info(f"  [Apriori]  {apriori_metrics.get('total_rules', 0):,} rules | avg_lift={apriori_metrics.get('avg_lift')}")
    logger.info(f"\n  ✓ JSON saved  → {out_path}")
    logger.info(f"  ✓ Charts      → {CHART_DIR}/")
    logger.info(f"  ✓ Total time  → {elapsed_total}s")
    logger.info("═"*60)

    return final_report


if __name__ == "__main__":
    main()

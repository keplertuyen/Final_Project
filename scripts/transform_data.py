"""
transform_data.py — Tầng 2 → Tầng 3: Biến đổi dữ liệu cleaned thành processed cho Recommend Engine

Pipeline:
  data/cleaned/products_cleaned.csv  →  data/processed/products_ready.csv
  data/cleaned/reviews_cleaned.csv   →  data/processed/reviews_user_2plus.csv (filter ≥2 reviews/user)
  
Biến đổi chính:
  - ingredients: parse Python-list-string → flatten lowercase text (cho TF-IDF vectorizer)
  - highlights:  parse Python-list-string → flatten lowercase text (cho Quiz scoring)
  - reviews:     filter chỉ giữ users có ≥ 2 reviews (cho SVD Collaborative Filtering)

Cách chạy:
  python scripts/transform_data.py
  python scripts/transform_data.py --verify   # So sánh trước/sau
"""

import os
import sys
import ast
import shutil
import argparse
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_DIR = os.path.join(BASE_DIR, "data", "cleaned")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")


# ──────────────────────────────────────────────────────────────
# Parse Functions (đồng bộ logic với clean_data.py)
# ──────────────────────────────────────────────────────────────

def parse_ingredients_to_text(raw) -> str:
    """
    Chuyển cột ingredients từ Python-list-string sang text phẳng lowercase.
    
    Input:  "['Water', 'Glycerin', 'Niacinamide']"  hoặc  "water, glycerin" (đã flatten)
    Output: "water, glycerin, niacinamide"
    """
    if pd.isna(raw) or str(raw).strip() in ("", "No ingredient data available"):
        return ""
    raw_str = str(raw)
    
    # Nếu đã flatten rồi (không chứa dấu "[") → chỉ lowercase
    if "[" not in raw_str:
        items = [i.strip().lower() for i in raw_str.split(",") if len(i.strip()) > 2]
        return ", ".join(items)
    
    # Parse Python list-string
    try:
        lst = ast.literal_eval(raw_str)
        if isinstance(lst, list):
            items = [i.strip().lower() for i in lst if len(str(i).strip()) > 2]
            return ", ".join(items)
    except (ValueError, SyntaxError):
        pass
    
    # Fallback: xử lý string thường
    items = [i.strip().lower() for i in raw_str.split(",") if len(i.strip()) > 2]
    return ", ".join(items)


def parse_highlights_to_text(raw) -> str:
    """
    Chuyển cột highlights từ Python-list-string sang text phẳng lowercase.
    
    Input:  "['Best for Oily Skin', 'Vegan', 'Clean at Sephora']"
    Output: "best for oily skin, vegan, clean at sephora"
    """
    if pd.isna(raw) or str(raw).strip() in ("", "[]"):
        return ""
    raw_str = str(raw)
    
    # Nếu đã flatten rồi → chỉ lowercase
    if "[" not in raw_str:
        return raw_str.strip().lower()
    
    # Parse Python list-string
    try:
        lst = ast.literal_eval(raw_str)
        if isinstance(lst, list):
            return ", ".join(str(item).strip().lower() for item in lst)
    except (ValueError, SyntaxError):
        pass
    
    # Fallback: strip brackets & quotes
    cleaned = raw_str.replace("[", "").replace("]", "").replace("'", "").replace('"', "")
    return cleaned.strip().lower()


# ──────────────────────────────────────────────────────────────
# Transform Functions
# ──────────────────────────────────────────────────────────────

def transform_products(verify: bool = False):
    """
    Tầng 2 → Tầng 3 cho Products:
    - Đọc products_cleaned.csv (baseline)
    - Flatten ingredients & highlights thành text thuần
    - Lưu products_ready.csv (cho recommend engine)
    """
    src = os.path.join(CLEANED_DIR, "products_cleaned.csv")
    dst = os.path.join(PROCESSED_DIR, "products_ready.csv")
    
    if not os.path.exists(src):
        print(f"  [ERROR] Không tìm thấy file: {src}")
        return False
    
    print(f"  Đọc: {src}")
    df = pd.read_csv(src, low_memory=False)
    print(f"  Kích thước: {df.shape[0]} dòng × {df.shape[1]} cột")
    
    # Lưu mẫu trước khi transform (để verify)
    if verify and "ingredients" in df.columns:
        sample_before = df[["product_id", "ingredients", "highlights"]].head(3).to_dict("records")
    
    # Flatten ingredients & highlights
    if "ingredients" in df.columns:
        df["ingredients"] = df["ingredients"].apply(parse_ingredients_to_text)
        print(f"  ✅ ingredients: đã flatten thành text ({df['ingredients'].str.len().mean():.0f} chars trung bình)")
    
    if "highlights" in df.columns:
        df["highlights"] = df["highlights"].apply(parse_highlights_to_text)
        print(f"  ✅ highlights: đã flatten thành text ({df['highlights'].str.len().mean():.0f} chars trung bình)")
    
    # Lưu
    df.to_csv(dst, index=False)
    print(f"  ✅ Đã lưu: {dst} ({os.path.getsize(dst) / 1024 / 1024:.1f} MB)")
    
    # Verify: so sánh trước/sau
    if verify and "ingredients" in df.columns:
        sample_after = df[["product_id", "ingredients", "highlights"]].head(3).to_dict("records")
        print("\n  ── So sánh mẫu trước/sau ──")
        for i, (before, after) in enumerate(zip(sample_before, sample_after)):
            pid = before["product_id"]
            print(f"\n  Product {pid}:")
            print(f"    ingredients TRƯỚC: {str(before['ingredients'])[:80]}...")
            print(f"    ingredients SAU:   {str(after['ingredients'])[:80]}...")
            print(f"    highlights TRƯỚC:  {str(before['highlights'])[:80]}...")
            print(f"    highlights SAU:    {str(after['highlights'])[:80]}...")
    
    return True


def transform_reviews():
    """
    Tầng 2 → Tầng 3 cho Reviews:
    - Đọc reviews_cleaned.csv (baseline)
    - Filter users có ≥ 2 reviews
    - Lưu reviews_user_2plus.csv (cho SVD CF training)
    """
    src = os.path.join(CLEANED_DIR, "reviews_cleaned.csv")
    dst = os.path.join(PROCESSED_DIR, "reviews_user_2plus.csv")
    
    if not os.path.exists(src):
        print(f"  [ERROR] Không tìm thấy file: {src}")
        return False
    
    print(f"  Đọc: {src}")
    df = pd.read_csv(src, low_memory=False)
    n_total = len(df)
    print(f"  Kích thước gốc: {n_total:,} reviews")
    
    # Filter users có ≥ 2 reviews
    if "author_id" in df.columns:
        user_counts = df["author_id"].value_counts()
        valid_users = user_counts[user_counts >= 2].index
        df = df[df["author_id"].isin(valid_users)]
        n_filtered = len(df)
        print(f"  ✅ Filter ≥ 2 reviews/user: {n_filtered:,} reviews ({n_total - n_filtered:,} loại bỏ)")
        print(f"     Số users giữ lại: {df['author_id'].nunique():,}")
    
    # Chỉ giữ cột cần thiết cho ML
    ml_cols = ["author_id", "product_id", "rating"]
    available_cols = [c for c in ml_cols if c in df.columns]
    df_ml = df[available_cols]
    
    df_ml.to_csv(dst, index=False)
    print(f"  ✅ Đã lưu: {dst} ({os.path.getsize(dst) / 1024 / 1024:.1f} MB)")
    return True


def copy_apriori_rules():
    """
    Copy apriori_rules.csv sang processed (nếu nằm ở cleaned).
    Apriori rules là derived data, thuộc Tầng 3.
    """
    src = os.path.join(CLEANED_DIR, "apriori_rules.csv")
    dst = os.path.join(PROCESSED_DIR, "apriori_rules.csv")
    
    if os.path.exists(src):
        shutil.copy2(src, dst)
        print(f"  ✅ Copy apriori_rules.csv → processed/ ({os.path.getsize(dst) / 1024 / 1024:.1f} MB)")
        return True
    else:
        print(f"  [SKIP] apriori_rules.csv chưa có trong cleaned/")
        return False


# ──────────────────────────────────────────────────────────────
# Summary Report
# ──────────────────────────────────────────────────────────────

def print_summary():
    """In báo cáo tóm tắt cả 3 tầng."""
    print("\n" + "=" * 70)
    print("  SUMMARY: Kiến trúc dữ liệu 3 tầng")
    print("=" * 70)
    
    tiers = [
        ("Tầng 1 — RAW", os.path.join(BASE_DIR, "sephora_data")),
        ("Tầng 2 — CLEANED", CLEANED_DIR),
        ("Tầng 3 — PROCESSED", PROCESSED_DIR),
    ]
    
    for label, path in tiers:
        print(f"\n  {label}: {path}")
        if os.path.exists(path):
            files = [f for f in os.listdir(path) if f.endswith(".csv")]
            for f in sorted(files):
                fpath = os.path.join(path, f)
                size_mb = os.path.getsize(fpath) / 1024 / 1024
                # Đếm dòng nhanh (chỉ cho file < 50MB)
                if size_mb < 50:
                    with open(fpath, "r") as fh:
                        n_lines = sum(1 for _ in fh) - 1  # trừ header
                    print(f"    {f:40s}  {size_mb:8.1f} MB  {n_lines:>10,} rows")
                else:
                    print(f"    {f:40s}  {size_mb:8.1f} MB  (quá lớn để đếm nhanh)")
        else:
            print(f"    [CHƯA TỒN TẠI]")


# ──────────────────────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Transform cleaned data (Tầng 2) → processed data (Tầng 3) cho Recommend Engine"
    )
    parser.add_argument("--verify", action="store_true", help="So sánh mẫu trước/sau transform")
    parser.add_argument("--summary-only", action="store_true", help="Chỉ in summary, không transform")
    args = parser.parse_args()
    
    if args.summary_only:
        print_summary()
        return
    
    print("=" * 70)
    print("  TRANSFORM DATA: Tầng 2 (cleaned) → Tầng 3 (processed)")
    print("=" * 70)
    
    # Tạo thư mục output
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    print(f"\n  Output dir: {PROCESSED_DIR}\n")
    
    # 1. Transform Products
    print("─" * 50)
    print("  [1/3] PRODUCTS: products_cleaned.csv → products_ready.csv")
    print("─" * 50)
    transform_products(verify=args.verify)
    
    # 2. Transform Reviews
    print(f"\n{'─' * 50}")
    print("  [2/3] REVIEWS: reviews_cleaned.csv → reviews_user_2plus.csv")
    print("─" * 50)
    transform_reviews()
    
    # 3. Copy Apriori Rules
    print(f"\n{'─' * 50}")
    print("  [3/3] APRIORI: copy apriori_rules.csv → processed/")
    print("─" * 50)
    copy_apriori_rules()
    
    # Summary
    print_summary()
    
    print("\n" + "=" * 70)
    print("  HOÀN THÀNH! Backend có thể load từ data/processed/")
    print("=" * 70)


if __name__ == "__main__":
    main()

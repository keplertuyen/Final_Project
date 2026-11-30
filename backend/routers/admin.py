from fastapi import APIRouter
from fastapi.responses import JSONResponse
import sys, os, traceback
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import get_products_df, get_reviews_df
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/dashboard")
def get_dashboard():
    """Admin dashboard analytics"""
    try:
        df = get_products_df()
        rev = get_reviews_df()

        # Products stats
        total_products = len(df)
        df = df.copy()

        def to_float(x):
            try:
                return float(str(x).replace("$", "").replace(",", "").strip())
            except Exception:
                return 0.0

        import pandas as _pd
        # pd.to_numeric handles mixed str/float safely — coerce bad values to NaN then fill 0
        df["price_usd_num"] = _pd.to_numeric(
            df["price_usd"].astype(str).str.replace("$", "", regex=False).str.replace(",", "", regex=False).str.strip(),
            errors="coerce"
        ).fillna(0.0)
        df["rating_num"] = _pd.to_numeric(df["rating"], errors="coerce").fillna(0.0)

        avg_price  = float(df["price_usd_num"].mean()) if total_products else 0.0
        avg_rating = float(df["rating_num"].mean())    if total_products else 0.0

        # Category distribution
        cat_dist = {
            str(k): int(v)
            for k, v in df["primary_category"].value_counts().head(9).items()
        }

        # Top brands
        top_brands = {
            str(k): int(v)
            for k, v in df.groupby("brand_name")["product_id"].count().nlargest(10).items()
        }

        # Price range distribution
        price_ranges = {
            "Budget (<$20)":     int((df["price_usd_num"] < 20).sum()),
            "Mid ($20-50)":      int(((df["price_usd_num"] >= 20) & (df["price_usd_num"] < 50)).sum()),
            "Premium ($50-100)": int(((df["price_usd_num"] >= 50) & (df["price_usd_num"] <= 100)).sum()),
            "Luxury (>$100)":    int((df["price_usd_num"] > 100).sum()),
        }

        # Rating distribution
        rating_dist = {}
        for r in [1, 2, 3, 4, 5]:
            count = int(((df["rating_num"] >= r - 0.5) & (df["rating_num"] < r + 0.5)).sum())
            rating_dist[str(r)] = count

        # Reviews stats
        reviews_stats = {}
        if not rev.empty:
            import numpy as np
            avg_rev_rating = 0.0
            if "rating" in rev.columns:
                try:
                    avg_rev_rating = round(float(rev["rating"].astype(float).mean()), 2)
                except Exception:
                    pass

            recommend_rate = 0.0
            if "is_recommended" in rev.columns:
                try:
                    vals = rev["is_recommended"].replace("", float("nan"))
                    recommend_rate = round(float(vals.astype(float).mean() * 100), 1)
                except Exception:
                    pass

            reviews_stats = {
                "total_reviews":  int(len(rev)),
                "unique_users":   int(rev["author_id"].nunique()) if "author_id" in rev.columns else 0,
                "avg_rating":     avg_rev_rating,
                "recommend_rate": recommend_rate,
            }
            if "skin_type" in rev.columns:
                reviews_stats["skin_type_distribution"] = {
                    str(k): int(v)
                    for k, v in rev["skin_type"].value_counts().head(6).items()
                }

        # Top products by loves
        top_products = []
        if "loves_count" in df.columns:
            top_df = df.nlargest(5, "loves_count")[
                ["product_id", "product_name", "brand_name", "rating", "loves_count", "price_usd"]
            ]
            # Convert to JSON-serialisable dicts
            for row in top_df.itertuples(index=False):
                top_products.append({
                    "product_id":   str(row.product_id),
                    "product_name": str(row.product_name),
                    "brand_name":   str(row.brand_name),
                    "rating":       to_float(row.rating),
                    "loves_count":  int(row.loves_count) if str(row.loves_count).isdigit() else 0,
                    "price_usd":    to_float(row.price_usd),
                })

        return {
            "products": {
                "total":            total_products,
                "avg_price":        round(avg_price, 2),
                "avg_rating":       round(avg_rating, 2),
                "total_brands":     int(df["brand_name"].nunique()),
                "total_categories": int(df["primary_category"].nunique()),
            },
            "category_distribution":    cat_dist,
            "brand_distribution":       top_brands,
            "price_range_distribution": price_ranges,
            "rating_distribution":      rating_dist,
            "reviews":                  reviews_stats,
            "top_products":             top_products,
        }

    except Exception as e:
        logger.error(f"Admin dashboard error: {e}\n{traceback.format_exc()}")
        return JSONResponse(status_code=500, content={"detail": str(e)})

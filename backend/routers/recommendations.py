"""
recommendations.py – Hệ thống gợi ý sản phẩm BeautyAI

Logic Skin Quiz (4 tầng):
  Tầng 1 – Category Filter: lọc tertiary_category từ lựa chọn của user
  Tầng 2 – Skin Type Score (+3): highlights khớp loại da
  Tầng 3 – Concern Score  (+2/concern): highlights khớp tình trạng da
  Tầng 4 – Sort: match_score ↓ → rating ↓ → loves_count ↓
"""

import ast
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, List
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models.recommender import model_manager
from database import get_products_df, get_product_by_id

router = APIRouter()


# ─── Request Models ─────────────────────────────────────────────────────────

class SkinQuizRequest(BaseModel):
    skin_type: str               # oily | dry | combination | normal | sensitive
    concerns: List[str] = []     # acne | aging | hydration | dark_spots | pores | dullness
    category: Optional[str] = None  # tertiary category label from quiz
    budget_max: Optional[float] = None  # 20 | 50 | 100 | 9999
    top_k: int = 12


class UserRecommendRequest(BaseModel):
    user_id: str
    top_k: int = 10


# ─── Mapping Tables (dựa trên phân tích thực tế DB) ──────────────────────────

# TẦNG 1: Quiz category label → danh sách tertiary_category trong DB
CATEGORY_MAP: dict[str, list[str]] = {
    "Moisturizers":           ["Moisturizers", "Mists & Essences", "Face Oils"],
    "Serums & Essences":      ["Face Serums", "Mists & Essences"],
    "Face Wash & Cleansers":  ["Face Wash & Cleansers", "Toners", "Exfoliators"],
    "Face Masks":             ["Face Masks", "Sheet Masks"],
    "Face Sunscreen":         ["Face Sunscreen"],
    "Anti-Aging":             ["Anti-Aging", "Face Serums", "Moisturizers"],
    "Shampoo":                ["Shampoo"],
    "Conditioner":            ["Conditioner"],
    "Hair Styling Products":  ["Hair Styling Products"],
}

# TẦNG 2: Loại da → highlight keywords trong DB (score +3 nếu bất kỳ keyword xuất hiện)
SKIN_TYPE_KEYWORDS: dict[str, list[str]] = {
    "oily":        ["best for oily, combo, normal skin", "best for oily skin"],
    "dry":         ["best for dry, combo, normal skin", "best for dry skin"],
    "combination": [
        "best for dry, combo, normal skin",
        "best for oily, combo, normal skin",
        "best for combination skin",
    ],
    "normal":      [
        "best for dry, combo, normal skin",
        "best for oily, combo, normal skin",
        "best for normal skin",
    ],
    "sensitive":   ["fragrance free", "without parabens", "good for: redness", "clean at sephora"],
}

# TẦNG 3: Concern → highlight keywords trong DB (score +2 mỗi concern khớp)
CONCERN_KEYWORDS: dict[str, list[str]] = {
    "acne":       ["good for: acne/blemishes"],
    "aging":      ["good for: anti-aging", "good for: loss of firmness", "plumping"],
    "hydration":  ["good for: dryness", "hydrating", "hyaluronic acid"],
    "dark_spots": ["good for: dark spots", "good for: dullness/uneven texture", "vitamin c", "niacinamide"],
    "pores":      ["good for: pores"],
    "dullness":   ["good for: dullness/uneven texture", "vitamin c", "aha/glycolic acid"],
}


# ─── Core Scoring Engine ──────────────────────────────────────────────────────

def _parse_highlights(raw) -> list[str]:
    """Chuyển cột highlights (string của list) thành list lowercase để tìm kiếm."""
    if not raw or str(raw) == "nan":
        return []
    try:
        return [item.lower() for item in ast.literal_eval(str(raw))]
    except Exception:
        return [str(raw).lower()]


def _compute_score(highlights_list: list[str], skin_kws: list[str], concern_kws_groups: list[list[str]]) -> float:
    """Tính điểm match cho 1 sản phẩm."""
    score = 0.0
    joined = " | ".join(highlights_list)

    # Tầng 2: skin type (+3, chỉ cộng 1 lần)
    if any(kw in joined for kw in skin_kws):
        score += 3.0

    # Tầng 3: mỗi concern khớp +2
    for kw_list in concern_kws_groups:
        if any(kw in joined for kw in kw_list):
            score += 2.0

    return score


def score_and_filter(
    df,
    skin_type: str,
    concerns: List[str],
    category: str,
    budget_min: float,
    budget_max: float,
    top_k: int = 12,
) -> list[dict]:
    """
    Thực hiện 4 tầng lọc + chấm điểm, trả về top_k sản phẩm.
    """
    result = df.copy()

    # ── Tầng 1: Lọc danh mục ──────────────────────────────────────────────
    target_tertiary = CATEGORY_MAP.get(category, [])
    if target_tertiary:
        filtered = result[result["tertiary_category"].isin(target_tertiary)]
        if len(filtered) > 0:
            result = filtered
        else:
            # Fallback: thử secondary_category
            if any("cleanser" in t.lower() or "wash" in t.lower() for t in target_tertiary):
                fb = result[result["secondary_category"] == "Cleansers"]
            elif any("serum" in t.lower() for t in target_tertiary):
                fb = result[result["secondary_category"] == "Treatments"]
            elif any("moisturi" in t.lower() for t in target_tertiary):
                fb = result[result["secondary_category"] == "Moisturizers"]
            else:
                fb = result[result["primary_category"] == "Skincare"]
            result = fb if len(fb) > 0 else result

    # ── Tầng 4a: Lọc giá ─────────────────────────────────────────────────
    result = result.copy()
    result["_price"] = result["price_usd"].apply(
        lambda x: float(x) if str(x).replace(".", "").replace("-", "").isdigit() else 0.0
    )
    price_filtered = result[
        (result["_price"] >= budget_min) &
        ((result["_price"] <= budget_max) if budget_max < 9999 else True)
    ]
    # Nếu không có sản phẩm trong khoảng giá → bỏ giá filter
    if len(price_filtered) >= 3:
        result = price_filtered
    elif len(price_filtered) > 0:
        result = price_filtered
    # else: giữ result trước khi lọc giá

    # ── Tầng 2+3: Chấm điểm highlights ───────────────────────────────────
    skin_kws = SKIN_TYPE_KEYWORDS.get(skin_type.lower(), [])
    concern_kws_groups = [CONCERN_KEYWORDS.get(c, []) for c in concerns]

    result["_h_list"] = result["highlights"].apply(_parse_highlights)
    result["_score"] = result["_h_list"].apply(
        lambda hl: _compute_score(hl, skin_kws, concern_kws_groups)
    )

    # Chuẩn hóa rating và loves để sắp xếp phụ
    result["_rating_f"] = result["rating"].apply(
        lambda x: float(x) if str(x).replace(".", "").isdigit() else 0.0
    )
    result["_loves_f"] = result["loves_count"].apply(
        lambda x: float(str(x).replace(",", "")) if str(x).replace(",", "").isdigit() else 0.0
    )

    # ── Tầng 4b: Sắp xếp và lấy top_k ──────────────────────────────────
    result = result.sort_values(
        by=["_score", "_rating_f", "_loves_f"],
        ascending=[False, False, False],
    )

    # Loại bỏ cột tạm
    result = result.drop(
        columns=["_price", "_h_list", "_score", "_rating_f", "_loves_f"],
        errors="ignore",
    )

    return result.head(top_k).to_dict(orient="records")


def get_quiz_recommendations(
    skin_type: str,
    concerns: List[str],
    category: str,
    budget_min: float = 0.0,
    budget_max: float = 9999.0,
    top_k: int = 12,
) -> list[dict]:
    """
    Hàm dùng chung cho Quiz endpoint và AI Chatbot.
    """
    df = get_products_df()
    return score_and_filter(df, skin_type, concerns, category, budget_min, budget_max, top_k)


# ─── API Endpoints ─────────────────────────────────────────────────────────────

@router.get("/similar/{product_id}")
def get_similar_products(product_id: str, top_k: int = Query(10, le=20)):
    """Content-Based: lấy sản phẩm tương tự"""
    cb = model_manager.get_cb()
    if cb is None:
        product = get_product_by_id(product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Sản phẩm không tìm thấy")
        df = get_products_df()
        cat = product.get("primary_category", "")
        similar = df[
            (df["primary_category"] == cat) & (df["product_id"] != product_id)
        ].head(top_k).to_dict(orient="records")
        return {"product_id": product_id, "similar": similar, "model": "fallback"}

    similar = cb.get_similar(product_id, top_k=top_k)
    return {"product_id": product_id, "similar": similar, "model": "content-based"}


@router.post("/skinquiz")
def recommend_from_skin_quiz(request: SkinQuizRequest):
    """
    Gợi ý sản phẩm từ Skin Quiz theo logic 4 tầng:
      1. Lọc tertiary_category → đúng loại sản phẩm người dùng cần
      2. Chấm điểm loại da (+3) từ highlights
      3. Chấm điểm concern (+2/concern) từ highlights
      4. Lọc khoảng giá → sắp xếp điểm → rating → loves_count
    """
    # Parse khoảng giá từ budget bracket
    bmax = float(request.budget_max) if request.budget_max else 9999.0
    if bmax == 20:
        budget_min, budget_max = 0.0, 20.0
    elif bmax == 50:
        budget_min, budget_max = 20.0, 50.0
    elif bmax == 100:
        budget_min, budget_max = 50.0, 100.0
    elif bmax < 9999:
        budget_min, budget_max = 0.0, bmax
    else:
        budget_min, budget_max = 0.0, 9999.0

    results = get_quiz_recommendations(
        skin_type=request.skin_type,
        concerns=request.concerns,
        category=request.category or "",
        budget_min=budget_min,
        budget_max=budget_max,
        top_k=request.top_k,
    )

    budget_label = f"${int(budget_min)}–${int(budget_max)}" if budget_max < 9999 else "Không giới hạn"

    return {
        "skin_type": request.skin_type,
        "concerns": request.concerns,
        "category": request.category,
        "budget_range": budget_label,
        "total_found": len(results),
        "recommendations": results,
        "model": "rule-based-scoring-v2",
    }


@router.post("/user")
def recommend_for_user(request: UserRecommendRequest):
    """Collaborative Filtering: gợi ý theo user"""
    cf = model_manager.get_cf()
    if cf is None:
        df = get_products_df()
        results = df.nlargest(request.top_k, "loves_count").to_dict(orient="records")
        return {"user_id": request.user_id, "recommendations": results, "model": "fallback"}

    recs = cf.get_recommendations(request.user_id, top_k=request.top_k)
    if not recs:
        df = get_products_df()
        recs = df.nlargest(request.top_k, "loves_count").to_dict(orient="records")
        return {"user_id": request.user_id, "recommendations": recs, "model": "trending"}

    return {"user_id": request.user_id, "recommendations": recs, "model": "collaborative-filtering"}


@router.get("/trending")
def get_trending(top_k: int = Query(12, le=20)):
    """Sản phẩm trending (nhiều loves nhất)"""
    df = get_products_df()
    trending = df.nlargest(top_k, "loves_count").to_dict(orient="records")
    return {"trending": trending}


@router.get("/featured")
def get_featured(top_k: int = Query(8, le=20)):
    """Sản phẩm nổi bật (rating cao + many reviews)"""
    df = get_products_df()
    df = df.copy()
    df["_rating"] = df["rating"].apply(lambda x: float(x) if str(x).replace(".", "").isdigit() else 0.0)
    df["_reviews"] = df["reviews"].apply(lambda x: float(x) if str(x).replace(".", "").isdigit() else 0.0)
    max_rev = df["_reviews"].max()
    df["_score"] = df["_rating"] * 0.7 + (df["_reviews"] / max_rev * 5 * 0.3 if max_rev > 0 else 0)
    featured = df.nlargest(top_k, "_score").drop(columns=["_rating", "_reviews", "_score"]).to_dict(orient="records")
    return {"featured": featured}


@router.get("/frequently-bought-together/{product_id}")
def get_frequently_bought_together(product_id: str, top_k: int = Query(4, le=10)):
    """Apriori Association Rule Mining: gợi ý các sản phẩm thường được mua/review cùng nhau"""
    apriori = model_manager.get_apriori()
    if apriori is None:
        # Fallback: trả về sản phẩm tương tự từ Content-Based nếu chưa nạp Apriori rules
        cb = model_manager.get_cb()
        if cb is not None:
            similar = cb.get_similar(product_id, top_k=top_k)
            return {"product_id": product_id, "recommendations": similar, "model": "fallback-content-based"}
        return {"product_id": product_id, "recommendations": [], "model": "none"}

    recs = apriori.get_frequently_bought_together(product_id, top_k=top_k)
    return {"product_id": product_id, "recommendations": recs, "model": "apriori-association-rules"}


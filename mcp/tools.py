"""
mcp/tools.py — Modular tool implementations for BeautyAI Model Context Protocol (MCP) Server.
Allows external AI agents to query the product catalog, analyze ingredients, and run recommendation engines.
"""

import os
import sys
from typing import Dict, List, Optional, Any

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
BACKEND_DIR = os.path.join(PROJECT_ROOT, "backend")
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from database import get_products_df, get_product_by_id, search_products
from models.recommender import model_manager
from models.ingredient_analyzer import analyze_ingredients_list, parse_ingredient_list, get_chatbot_response


def tool_search_products(
    query: str = "",
    category: str = "",
    brand: str = "",
    min_price: float = 0.0,
    max_price: float = 99999.0,
    min_rating: float = 0.0,
    page: int = 1,
    per_page: int = 10,
) -> Dict[str, Any]:
    """Search and filter through 8,494 Sephora products in memory."""
    return search_products(
        query=query,
        category=category,
        brand=brand,
        min_price=min_price,
        max_price=max_price,
        min_rating=min_rating,
        page=page,
        per_page=per_page,
    )


def tool_get_product_detail(product_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve full product details including highlights, ingredients, price, and rating."""
    return get_product_by_id(product_id)


def tool_analyze_ingredients(ingredients_text: str) -> Dict[str, Any]:
    """Analyze cosmetics ingredient list for safety, irritants, acne risk, and beneficial actives."""
    parsed = parse_ingredient_list(ingredients_text)
    return analyze_ingredients_list(parsed)


def tool_recommend_skin_quiz(
    skin_type: str,
    concerns: List[str],
    category: str = "Moisturizers",
    budget_max: float = 9999.0,
    top_k: int = 5,
) -> Dict[str, Any]:
    """Execute the 4-tier deterministic skin quiz scoring algorithm."""
    from routers.recommendations import get_quiz_recommendations
    
    bmax = float(budget_max)
    if bmax == 20:
        bmin, bmax = 0.0, 20.0
    elif bmax == 50:
        bmin, bmax = 20.0, 50.0
    elif bmax == 100:
        bmin, bmax = 50.0, 100.0
    else:
        bmin, bmax = 0.0, 9999.0

    recs = get_quiz_recommendations(
        skin_type=skin_type,
        concerns=concerns,
        category=category,
        budget_min=bmin,
        budget_max=bmax,
        top_k=top_k,
    )
    return {
        "skin_type": skin_type,
        "concerns": concerns,
        "category": category,
        "recommendations": recs,
    }


def tool_get_similar_products(product_id: str, top_k: int = 5) -> List[Dict[str, Any]]:
    """Retrieve top-K similar products using Content-Based TF-IDF and Cosine Similarity."""
    cb = model_manager.get_cb()
    if cb is not None:
        return cb.get_similar(product_id, top_k=top_k)
    return []


def tool_get_bought_together(product_id: str, top_k: int = 4) -> List[Dict[str, Any]]:
    """Retrieve products frequently bought or reviewed together based on Apriori Association Rules."""
    apriori = model_manager.get_apriori()
    if apriori is not None:
        return apriori.get_frequently_bought_together(product_id, top_k=top_k)
    return []

from fastapi import APIRouter, Query
from pydantic import BaseModel
from typing import Optional
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import (
    search_products,
    get_product_by_id,
    get_categories,
    get_brands,
    get_app_settings,
    update_app_settings,
)

router = APIRouter()


class CurrencySettingsUpdate(BaseModel):
    usd_vnd_rate: Optional[float] = None
    default_currency: Optional[str] = None


@router.get("/")
def list_products(
    query: str = Query("", description="Tìm kiếm theo tên, brand, category, ingredient"),
    category: str = Query("", description="Lọc theo category"),
    brand: str = Query("", description="Lọc theo brand"),
    min_price: float = Query(0),
    max_price: float = Query(99999),
    min_rating: float = Query(0),
    skin_type: str = Query(""),
    sort_by: str = Query("rating", description="rating|price_asc|price_desc|loves|reviews"),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    highlights_filter: str = Query("", description="Chứng nhận: Vegan,Cruelty-Free,Clean at Sephora"),
    free_from: str = Query("", description="Loại trừ: fragrance_free,paraben_free,alcohol_free,sulfate_free"),
    active_ingredients: str = Query("", description="Hoạt chất: niacinamide,bha,aha,retinol,hyaluronic acid,vitamin c,centella,ceramide,peptide"),
):
    return search_products(
        query=query, category=category, brand=brand,
        min_price=min_price, max_price=max_price,
        min_rating=min_rating, skin_type=skin_type,
        sort_by=sort_by, page=page, per_page=per_page,
        highlights_filter=highlights_filter,
        free_from=free_from,
        active_ingredients=active_ingredients,
    )


@router.get("/settings/currency")
def get_currency_settings():
    """Lấy cấu hình tiền tệ (tỷ giá USD <-> VND và đơn vị mặc định)"""
    return get_app_settings()


@router.put("/settings/currency")
def save_currency_settings(req: CurrencySettingsUpdate):
    """Cập nhật tỷ giá USD <-> VND hoặc đơn vị tiền tệ mặc định"""
    updates = {}
    if req.usd_vnd_rate is not None and req.usd_vnd_rate > 0:
        updates["usd_vnd_rate"] = float(req.usd_vnd_rate)
    if req.default_currency in ("VND", "USD"):
        updates["default_currency"] = req.default_currency
    return update_app_settings(updates)


@router.get("/categories")
def list_categories():
    return {"categories": get_categories()}


@router.get("/brands")
def list_brands():
    return {"brands": get_brands()}


@router.get("/{product_id}")
def get_product(product_id: str):
    product = get_product_by_id(product_id)
    if not product:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Sản phẩm không tìm thấy")
    return product


@router.get("/{product_id}/qrcode")
def get_product_qrcode(product_id: str):
    """Tạo mã QR tra cứu nhanh sản phẩm phục vụ mobile scanning và in ấn."""
    product = get_product_by_id(product_id)
    if not product:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Sản phẩm không tìm thấy")
    
    from utils.barcode import get_qr_data_uri, get_barcode_data_uri
    lookup_url = f"https://beautyai.app/products/{product_id}"
    return {
        "product_id": product_id,
        "product_name": product.get("product_name", ""),
        "lookup_url": lookup_url,
        "qr_code_svg": get_qr_data_uri(lookup_url),
        "barcode_svg": get_barcode_data_uri(product_id),
    }

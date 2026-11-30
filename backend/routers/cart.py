from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel
from typing import List, Dict, Optional
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import (
    get_cart,
    update_cart,
    create_order,
    get_product_by_id,
    get_app_settings,
    convert_usd_to_vnd,
    DEFAULT_USD_VND_RATE,
)
from models.ingredient_analyzer import detect_product_conflicts
from routers.users import decode_token

router = APIRouter()


class CartItem(BaseModel):
    product_id: str
    quantity: int = 1


class CheckoutRequest(BaseModel):
    shipping_name: str
    shipping_address: str
    shipping_phone: str
    payment_method: str = "cod"
    note: Optional[str] = ""
    currency: str = "VND"
    exchange_rate: Optional[float] = None


def get_user_id_from_header(authorization: Optional[str]) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Chưa đăng nhập")
    user_id = decode_token(authorization.replace("Bearer ", ""))
    if not user_id:
        raise HTTPException(status_code=401, detail="Token không hợp lệ")
    return user_id


@router.get("/")
def get_cart_items(authorization: Optional[str] = Header(None), accept_language: str = Header("vi")):
    user_id = get_user_id_from_header(authorization)
    cart = get_cart(user_id)
    rate = float(get_app_settings().get("usd_vnd_rate", DEFAULT_USD_VND_RATE))
    lang = "en" if accept_language and "en" in accept_language.lower() else "vi"
    # Enrich with product info
    enriched = []
    raw_products = []
    total = 0.0
    for item in cart:
        product = get_product_by_id(item["product_id"])
        if product:
            raw_products.append(product)
            price = float(product.get("price_usd", 0))
            qty = item.get("quantity", 1)
            sub_usd = round(price * qty, 2)
            enriched.append({
                **item,
                "product_name": product.get("product_name", ""),
                "brand_name": product.get("brand_name", ""),
                "price_usd": price,
                "price_vnd": convert_usd_to_vnd(price, rate),
                "rating": product.get("rating", 0),
                "subtotal": sub_usd,
                "subtotal_vnd": convert_usd_to_vnd(sub_usd, rate),
            })
            total += sub_usd
    conflict_report = detect_product_conflicts(raw_products, lang=lang)
    total_usd = round(total, 2)
    return {
        "cart": enriched,
        "total": total_usd,
        "total_usd": total_usd,
        "total_vnd": convert_usd_to_vnd(total_usd, rate),
        "exchange_rate": rate,
        "item_count": len(enriched),
        "conflict_report": conflict_report,
    }


@router.post("/add")
def add_to_cart(item: CartItem, authorization: Optional[str] = Header(None)):
    user_id = get_user_id_from_header(authorization)
    cart = get_cart(user_id)
    # Check if already in cart
    for cart_item in cart:
        if cart_item["product_id"] == item.product_id:
            cart_item["quantity"] += item.quantity
            update_cart(user_id, cart)
            return {"message": "Đã cập nhật số lượng", "cart_count": len(cart)}
    cart.append(item.model_dump())
    update_cart(user_id, cart)
    return {"message": "Đã thêm vào giỏ hàng!", "cart_count": len(cart)}


@router.put("/update/{product_id}")
def update_cart_item(product_id: str, quantity: int, authorization: Optional[str] = Header(None)):
    user_id = get_user_id_from_header(authorization)
    cart = get_cart(user_id)
    if quantity <= 0:
        cart = [i for i in cart if i["product_id"] != product_id]
    else:
        for item in cart:
            if item["product_id"] == product_id:
                item["quantity"] = quantity
    update_cart(user_id, cart)
    return {"message": "Đã cập nhật giỏ hàng"}


@router.delete("/remove/{product_id}")
def remove_from_cart(product_id: str, authorization: Optional[str] = Header(None)):
    user_id = get_user_id_from_header(authorization)
    cart = get_cart(user_id)
    cart = [i for i in cart if i["product_id"] != product_id]
    update_cart(user_id, cart)
    return {"message": "Đã xóa khỏi giỏ hàng"}


@router.delete("/clear")
def clear_cart(authorization: Optional[str] = Header(None)):
    user_id = get_user_id_from_header(authorization)
    update_cart(user_id, [])
    return {"message": "Đã xóa toàn bộ giỏ hàng"}


@router.post("/checkout")
def checkout(req: CheckoutRequest, authorization: Optional[str] = Header(None)):
    user_id = get_user_id_from_header(authorization)
    cart = get_cart(user_id)
    if not cart:
        raise HTTPException(status_code=400, detail="Giỏ hàng trống")
    
    rate = float(req.exchange_rate or get_app_settings().get("usd_vnd_rate", DEFAULT_USD_VND_RATE))
    items_detail = []
    total = 0.0
    for item in cart:
        product = get_product_by_id(item["product_id"])
        if product:
            price = float(product.get("price_usd", 0))
            qty = item.get("quantity", 1)
            sub_usd = round(price * qty, 2)
            items_detail.append({
                "product_id": item["product_id"],
                "product_name": product.get("product_name", ""),
                "quantity": qty,
                "price_usd": price,
                "price_vnd": convert_usd_to_vnd(price, rate),
                "subtotal": sub_usd,
                "subtotal_vnd": convert_usd_to_vnd(sub_usd, rate),
            })
            total += sub_usd
    
    total_usd = round(total, 2)
    total_vnd = convert_usd_to_vnd(total_usd, rate)
    order_data = {
        "user_id": user_id,
        "items": items_detail,
        "total": total_usd,
        "total_usd": total_usd,
        "total_vnd": total_vnd,
        "currency": req.currency or "VND",
        "exchange_rate": rate,
        "shipping_name": req.shipping_name,
        "shipping_address": req.shipping_address,
        "shipping_phone": req.shipping_phone,
        "payment_method": req.payment_method,
        "note": req.note,
    }
    order_id = create_order(user_id, order_data)
    update_cart(user_id, [])  # Clear cart after checkout
    
    return {
        "message": "Đặt hàng thành công! 🎉",
        "order_id": order_id,
        "total": total_usd,
        "total_usd": total_usd,
        "total_vnd": total_vnd,
        "currency": req.currency or "VND",
        "exchange_rate": rate,
        "estimated_delivery": "3-5 ngày làm việc",
    }

from fastapi import APIRouter, HTTPException, Header
from typing import Optional, List
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import get_wishlist, toggle_wishlist, get_products_df
from routers.users import decode_token

router = APIRouter()


def get_user_id(authorization: Optional[str]) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Chưa đăng nhập")
    user_id = decode_token(authorization.replace("Bearer ", ""))
    if not user_id:
        raise HTTPException(status_code=401, detail="Token không hợp lệ")
    return user_id


@router.get("/")
def get_wishlist_items(authorization: Optional[str] = Header(None)):
    user_id = get_user_id(authorization)
    wishlist_ids = get_wishlist(user_id)
    if not wishlist_ids:
        return {"wishlist": [], "count": 0}
    
    df = get_products_df()
    products = df[df["product_id"].isin(wishlist_ids)].to_dict(orient="records")
    return {"wishlist": products, "count": len(products)}


@router.post("/toggle/{product_id}")
def toggle_wishlist_item(product_id: str, authorization: Optional[str] = Header(None)):
    user_id = get_user_id(authorization)
    added = toggle_wishlist(user_id, product_id)
    return {
        "message": "Đã thêm vào yêu thích 💕" if added else "Đã xóa khỏi yêu thích",
        "added": added,
        "product_id": product_id,
    }


@router.get("/check/{product_id}")
def check_wishlist(product_id: str, authorization: Optional[str] = Header(None)):
    user_id = get_user_id(authorization)
    wishlist_ids = get_wishlist(user_id)
    return {"in_wishlist": product_id in wishlist_ids}

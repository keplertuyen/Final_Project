from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import get_reviews_for_product, add_review

router = APIRouter()


class ReviewCreate(BaseModel):
    product_id: str
    author_id: str
    author_name: str
    rating: int
    review_title: Optional[str] = ""
    review_text: str
    skin_type: Optional[str] = ""
    is_recommended: int = 1


@router.get("/{product_id}")
def get_reviews(product_id: str, page: int = Query(1, ge=1), per_page: int = Query(10, ge=1, le=50)):
    return get_reviews_for_product(product_id, page=page, per_page=per_page)


@router.post("/")
def create_review(review: ReviewCreate):
    if review.rating < 1 or review.rating > 5:
        raise HTTPException(status_code=400, detail="Rating phải từ 1 đến 5")
    if len(review.review_text.strip()) < 10:
        raise HTTPException(status_code=400, detail="Nội dung review quá ngắn (tối thiểu 10 ký tự)")
    
    data = review.model_dump()
    data["submission_time"] = datetime.now().isoformat()
    data["is_user_submitted"] = True
    result = add_review(review.product_id, data)
    return {"message": "Cảm ơn bạn đã đánh giá!", "review": result}

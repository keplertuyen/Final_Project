from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models.ingredient_analyzer import (
    parse_ingredient_list,
    analyze_ingredients_list,
    detect_target_area,
    detect_product_conflicts,
    INGREDIENT_DB,
    SKIN_TYPE_MAP,
    TARGET_AREAS,
    TRANSLATIONS_EN,
)
from database import get_product_by_id

router = APIRouter()


class AnalyzeRequest(BaseModel):
    ingredients_text: str
    skin_type: Optional[str] = None
    target_area: Optional[str] = None  # "face", "hair", "body"
    category: Optional[str] = None
    condition: Optional[str] = None


class ConflictCheckRequest(BaseModel):
    product_ids: List[str]


@router.post("/analyze")
def analyze_ingredients(request: AnalyzeRequest, accept_language: str = Header("vi")):
    """Phân tích danh sách thành phần theo vùng (Mặt, Tóc, Body)"""
    if not request.ingredients_text.strip():
        raise HTTPException(status_code=400, detail="Vui lòng nhập danh sách thành phần")
    
    ingredients = parse_ingredient_list(request.ingredients_text)
    if not ingredients:
        raise HTTPException(status_code=400, detail="Không parse được danh sách thành phần")

    # Xác định vùng mục tiêu
    target_area = request.target_area
    if not target_area and request.category:
        target_area = detect_target_area(request.category)
    if not target_area or target_area not in TARGET_AREAS:
        target_area = "face"

    condition = request.condition or request.skin_type
    result = analyze_ingredients_list(ingredients, target_area=target_area, condition=condition)
    
    lang = "en" if accept_language and "en" in accept_language.lower() else "vi"
    
    # Đánh giá phù hợp với condition hoặc skin_type của user
    if condition:
        cond_key = condition.lower()
        compatible_for_user = []
        for info in result["identified"]:
            stypes = info.get("skin_types", [])
            cmatches = info.get("condition_matches", [])
            if "all" in stypes or cond_key in stypes or cond_key in cmatches:
                compatible_for_user.append(info["name"])
        result["suitable_for_your_skin"] = compatible_for_user

        area_conds = TARGET_AREAS.get(target_area, {}).get("conditions", {})
        if cond_key in area_conds:
            result["your_skin_type"] = area_conds[cond_key]["en_name" if lang == "en" else "vi_name"]
        else:
            result["your_skin_type"] = SKIN_TYPE_MAP.get(cond_key, cond_key.title() if lang == "en" else cond_key)
            
    if lang == "en":
        # Translate identified ingredients
        for info in result["identified"]:
            if info.get("vi_name"):
                info["vi_name"] = TRANSLATIONS_EN.get(info["vi_name"].lower(), info["vi_name"])
            if info.get("function"):
                info["function"] = TRANSLATIONS_EN.get(info["function"].lower(), info["function"])
            if info.get("benefits"):
                info["benefits"] = [TRANSLATIONS_EN.get(b.lower(), b) for b in info["benefits"]]
            if info.get("caution"):
                info["caution"] = TRANSLATIONS_EN.get(info["caution"].lower(), info["caution"])
        
        # Translate overall benefits list
        if result.get("benefits"):
            result["benefits"] = list(set(TRANSLATIONS_EN.get(b.lower(), b) for b in result["benefits"]))
            
        # Translate cautions list
        if result.get("cautions"):
            for c in result["cautions"]:
                c["caution"] = TRANSLATIONS_EN.get(c.get("caution", "").lower(), c.get("caution"))
                if c.get("message"):
                    c["message"] = TRANSLATIONS_EN.get(c.get("message", "").lower(), c.get("message"))
                
        # Translate combination warnings
        if result.get("combination_warnings"):
            for w in result["combination_warnings"]:
                w["warning"] = TRANSLATIONS_EN.get(w.get("warning", "").lower(), w.get("warning"))
                w["message"] = TRANSLATIONS_EN.get(w.get("message", "").lower(), w.get("message"))
                
        # Translate compatible conditions
        if result.get("compatible_skin_types"):
            for c in result["compatible_skin_types"]:
                c["vi_name"] = c.get("en_name", c.get("vi_name"))

        if result.get("target_area_info"):
            result["target_area_info"]["name"] = result["target_area_info"].get("en_name", result["target_area_info"].get("vi_name"))
                
    return result


@router.get("/target-areas")
def get_target_areas():
    """Trả về danh mục các vùng phân tích (Mặt, Tóc, Body) và các tình trạng liên quan"""
    return {"target_areas": TARGET_AREAS}


@router.get("/database")
def get_ingredient_database():
    """Trả về toàn bộ database thành phần"""
    return {
        "ingredients": [
            {"key": k, **v} for k, v in INGREDIENT_DB.items()
        ],
        "total": len(INGREDIENT_DB),
        "target_areas": list(TARGET_AREAS.keys()),
    }


@router.get("/skintype-guide")
def get_skintype_guide():
    """Hướng dẫn thành phần theo loại da và tình trạng tóc/body"""
    guide = {
        # Face
        "dry": {
            "vi_name": "Da khô (Face)",
            "recommended": ["hyaluronic acid", "glycerin", "ceramide", "squalane", "panthenol"],
            "avoid": ["alcohol denat", "fragrance", "salicylic acid"],
            "tip": "Ưu tiên kem dưỡng ẩm dạng cream đậm đặc, khóa ẩm 2 lần/ngày.",
        },
        "oily": {
            "vi_name": "Da dầu (Face)",
            "recommended": ["niacinamide", "salicylic acid", "zinc", "glycolic acid"],
            "avoid": ["heavy oils", "comedogenic ingredients"],
            "tip": "Dùng gel dưỡng ẩm mỏng nhẹ không bít tắc, không bỏ qua bước cấp nước.",
        },
        "sensitive": {
            "vi_name": "Da nhạy cảm (Face)",
            "recommended": ["centella asiatica", "panthenol", "ceramide", "colloidal oatmeal"],
            "avoid": ["fragrance", "alcohol denat", "retinol", "aha/bha nồng độ cao"],
            "tip": "Tối giản các bước, luôn patch-test trước khi thoa toàn mặt.",
        },
        "combination": {
            "vi_name": "Da hỗn hợp (Face)",
            "recommended": ["niacinamide", "hyaluronic acid", "lactic acid"],
            "avoid": ["heavy oils ở vùng chữ T"],
            "tip": "Có thể thoa gel nhẹ cho vùng trán mũi và cream cho hai bên má.",
        },
        "acne": {
            "vi_name": "Da mụn (Face)",
            "recommended": ["salicylic acid", "niacinamide", "centella asiatica", "zinc"],
            "avoid": ["fragrance", "heavy oils", "dầu dừa bôi mặt"],
            "tip": "Không nặn mụn, giữ vệ sinh cọ trang điểm và vỏ gối.",
        },
        # Hair
        "dry-damaged": {
            "vi_name": "Tóc khô xơ & hư tổn (Hair)",
            "recommended": ["hydrolyzed keratin", "argan oil", "behentrimonium chloride", "shea butter"],
            "avoid": ["sulfates tẩy mạnh", "alcohol denat"],
            "tip": "Dùng mặt nạ ủ tóc 1-2 lần/tuần, dùng dầu dưỡng ngọn tóc trước khi sấy.",
        },
        "dandruff": {
            "vi_name": "Da đầu gàu & ngứa (Scalp)",
            "recommended": ["zinc pyrithione", "tea tree oil", "salicylic acid", "ketoconazole"],
            "avoid": ["bôi dầu dưỡng sát chân tóc", "gội nước quá nóng"],
            "tip": "Massage da đầu nhẹ nhàng bằng đầu ngón tay, không cào móng tay gây xước.",
        },
        "hair-loss": {
            "vi_name": "Tóc thưa rụng & yếu (Hair)",
            "recommended": ["biotin", "caffeine", "rosemary oil", "peptides", "panthenol"],
            "avoid": ["cột tóc quá chặt", "nhiệt độ máy ép quá cao"],
            "tip": "Thoa tinh chất kích mọc tóc kết hợp massage 3-5 phút mỗi tối.",
        },
        # Body
        "keratosis-pilaris": {
            "vi_name": "Viêm nang lông & sần sùi KP (Body)",
            "recommended": ["urea", "lactic acid", "salicylic acid", "ceramide"],
            "avoid": ["chà xát cọ tắm quá mạnh làm xước da"],
            "tip": "Dưỡng thể chứa Urea hoặc AHA hàng ngày ngay sau khi tắm khi da còn ẩm.",
        },
        "dry-cracked": {
            "vi_name": "Da body khô nứt nẻ (Body)",
            "recommended": ["shea butter", "cocoa butter", "colloidal oatmeal", "allantoin"],
            "avoid": ["tắm nước quá nóng", "xà phòng tẩy rửa mạnh"],
            "tip": "Bôi bơ dưỡng thể dày lên gót chân và khuỷu tay trước khi đi ngủ.",
        },
    }
    return {
        "guide": guide,
        "skin_types": list(SKIN_TYPE_MAP.items()),
        "target_areas": TARGET_AREAS,
    }


@router.post("/check-conflicts")
def check_product_conflicts(request: ConflictCheckRequest, accept_language: str = Header("vi")):
    """Kiểm tra xung đột hoạt chất giữa danh sách sản phẩm trong Giỏ hàng hoặc Routine (FR-07.1)"""
    lang = "en" if accept_language and "en" in accept_language.lower() else "vi"
    products = []
    for pid in request.product_ids:
        prod = get_product_by_id(pid)
        if prod:
            products.append(prod)
    return detect_product_conflicts(products, lang=lang)

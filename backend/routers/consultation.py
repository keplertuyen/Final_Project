from fastapi import APIRouter, Header
from pydantic import BaseModel
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models.ingredient_analyzer import get_chatbot_response

router = APIRouter()

# Lazy import để tránh circular dependency
def _get_quiz_recs(skin_type, concerns, category="", top_k=5):
    """Wrapper gọi quiz recommendation engine từ chatbot."""
    try:
        from routers.recommendations import get_quiz_recommendations
        return get_quiz_recommendations(
            skin_type=skin_type,
            concerns=concerns,
            category=category,
            budget_min=0.0,
            budget_max=9999.0,
            top_k=top_k,
        )
    except Exception:
        return []


class ChatMessage(BaseModel):
    message: str
    user_id: str = "guest"


class ContactForm(BaseModel):
    name: str
    email: str
    subject: str
    message: str


FAQ_LIST = [
    {
        "question": "Làm sao biết sản phẩm phù hợp với loại da của tôi?",
        "answer": "Hãy dùng tính năng Skin Quiz của chúng tôi! Trả lời 5 câu hỏi đơn giản và hệ thống AI sẽ gợi ý sản phẩm phù hợp nhất với loại da và vấn đề da của bạn.",
    },
    {
        "question": "Niacinamide và Vitamin C có dùng cùng được không?",
        "answer": "Có thể dùng cùng, nhưng có ý kiến cho rằng chúng có thể làm giảm hiệu quả của nhau. Tốt nhất là dùng Vitamin C buổi sáng và Niacinamide buổi tối, hoặc dùng xen kẽ ngày.",
    },
    {
        "question": "Retinol dùng như thế nào cho đúng?",
        "answer": "Bắt đầu với nồng độ thấp (0.025-0.05%), chỉ dùng buổi tối 2-3 lần/tuần. Luôn thoa kem chống nắng buổi sáng. Không dùng khi mang thai. Sau 4-6 tuần có thể tăng tần suất.",
    },
    {
        "question": "Da dầu có cần dưỡng ẩm không?",
        "answer": "CÓ! Da dầu thiếu ẩm sẽ tiết dầu nhiều hơn để bù đắp. Hãy chọn moisturizer dạng gel nhẹ, không gây bít lỗ chân lông (non-comedogenic).",
    },
    {
        "question": "Tôi nên patch test sản phẩm mới như thế nào?",
        "answer": "Thoa một lượng nhỏ sản phẩm lên vùng da sau tai hoặc cổ tay, để 24-48 tiếng. Nếu không có phản ứng (đỏ, ngứa, nổi mẩn) thì an toàn để dùng.",
    },
    {
        "question": "Bao lâu mới thấy hiệu quả của skincare?",
        "answer": "Mỗi sản phẩm có thời gian hiệu quả khác nhau: Dưỡng ẩm (ngay lập tức), Niacinamide (4-8 tuần), Retinol (12-16 tuần), Vitamin C (4-8 tuần). Hãy kiên nhẫn!",
    },
]

FAQ_LIST_EN = [
    {
        "question": "How do I know if a product is suitable for my skin type?",
        "answer": "Use our Skin Quiz! Answer 5 simple questions and our AI system will suggest the most suitable products for your skin type and concerns.",
    },
    {
        "question": "Can I use Niacinamide and Vitamin C together?",
        "answer": "Yes, they can be used together, but some suggest they may reduce each other's effectiveness. It is best to use Vitamin C in the morning and Niacinamide in the evening, or alternate days.",
    },
    {
        "question": "How do I use Retinol correctly?",
        "answer": "Start with a low concentration (0.025-0.05%), using it only in the evening 2-3 times a week. Always apply sunscreen in the morning. Do not use during pregnancy. Increase frequency after 4-6 weeks.",
    },
    {
        "question": "Does oily skin need moisturizer?",
        "answer": "YES! Dehydrated oily skin will produce more sebum to compensate. Choose a lightweight gel moisturizer that is non-comedogenic.",
    },
    {
        "question": "How should I patch test a new product?",
        "answer": "Apply a small amount of product behind your ear or on your wrist, leave it for 24-48 hours. If there is no reaction (redness, itching, rash), it is safe to use.",
    },
    {
        "question": "How long does it take to see skincare results?",
        "answer": "Each product has a different timeframe: Moisturizer (immediate), Niacinamide (4-8 weeks), Retinol (12-16 weeks), Vitamin C (4-8 weeks). Please be patient!",
    },
]


@router.post("/chat")
def chat_with_bot(msg: ChatMessage, accept_language: str = Header("vi")):
    raw_lang = accept_language if isinstance(accept_language, str) else "vi"
    lang = "en" if "en" in raw_lang.lower() else "vi"
    m_lower = msg.message.lower()

    # ── 1. Triage Bệnh lý cấp tính (Medical Safety Triage & Zalo Routing) ──
    pathology_keywords = [
        "viêm", "mủ", "corticoid", "kem trộn", "dị ứng nặng",
        "lở loét", "nhiễm trùng", "teo da", "bệnh lý", "rỉ dịch",
        "phỏng rát", "bỏng rát", "sưng phù"
    ]
    is_pathology = any(kw in m_lower for kw in pathology_keywords)

    if is_pathology:
        warning_msg_vi = (
            "⚠️ **CẢNH BÁO AN TOÀN Y KHOA**: Tình trạng da của bạn có dấu hiệu bệnh lý viêm cấp tính "
            "hoặc biến chứng nghi ngờ do nhiễm Corticoid / kích ứng nặng. Theo quy chuẩn an toàn của BeautyAI, "
            "hệ thống tạm ngừng gợi ý mỹ phẩm thông thường để tránh làm tổn thương thêm hàng rào bảo vệ da.\n\n"
            "Xin vui lòng kết nối trực tiếp với **Bác sĩ Da liễu chuyên khoa** qua Zalo để được thăm khám và chẩn đoán lâm sàng 1-1."
        )
        warning_msg_en = (
            "⚠️ **MEDICAL SAFETY ALERT**: Your skin symptoms indicate severe inflammation or potential "
            "chemical damage. In compliance with BeautyAI safety protocols, automated cosmetic recommendations "
            "are suspended to prevent further skin barrier damage.\n\n"
            "Please consult directly with a certified Dermatologist via Zalo for clinical 1-on-1 assessment."
        )
        return {
            "user_message": msg.message,
            "bot_response": warning_msg_en if lang == "en" else warning_msg_vi,
            "is_pathology": True,
            "zalo_deep_link": "https://zalo.me/0908123456",
            "suggested_action": (
                "Immediately discontinue all active treatments (AHA/BHA, Retinol, Vitamin C). Clean gently with 0.9% saline."
                if lang == "en" else
                "Tạm ngưng tất cả các sản phẩm treatment (AHA/BHA, Retinol, Vitamin C). Chỉ rửa mặt nhẹ nhàng bằng nước muối sinh lý 0.9%."
            ),
            "recommended_products": [],
            "timestamp": __import__("datetime").datetime.now().isoformat(),
        }

    # ── 2. Xử lý phản hồi thông thường (Gemini / Predefined Rules) ──
    response = get_chatbot_response(msg.message, lang)

    # ── 3. Detect intent: gợi ý sản phẩm ──────────────────────────────────
    rec_intent_keywords = [
        "gợi ý", "sản phẩm", "recommend", "product", "suggest",
        "nên dùng", "dùng gì", "mua gì", "nên mua",
    ]
    skin_type_map = {
        "da dầu": "oily", "oily": "oily", "nhờn": "oily",
        "da khô": "dry",  "dry":  "dry",
        "da hỗn hợp": "combination", "combination": "combination",
        "da nhạy cảm": "sensitive",  "sensitive": "sensitive",
        "da thường": "normal",       "normal": "normal",
    }
    concern_map = {
        "mụn": "acne",       "acne": "acne",     "blemish": "acne",
        "lão hóa": "aging",  "aging": "aging",    "nếp nhăn": "aging",
        "lỗ chân lông": "pores", "pores": "pores",
        "thâm": "dark_spots", "dark spot": "dark_spots",
        "thiếu ẩm": "hydration", "hydration": "hydration", "khô": "hydration",
        "sạm": "dullness",   "dull": "dullness",
    }

    recommended_products = []
    if any(kw in m_lower for kw in rec_intent_keywords):
        detected_skin = next(
            (v for k, v in skin_type_map.items() if k in m_lower), "normal"
        )
        detected_concerns = list({
            v for k, v in concern_map.items() if k in m_lower
        })
        recommended_products = _get_quiz_recs(
            skin_type=detected_skin,
            concerns=detected_concerns,
            top_k=4,
        )

    return {
        "user_message": msg.message,
        "bot_response": response,
        "is_pathology": False,
        "zalo_deep_link": None,
        "recommended_products": recommended_products,
        "timestamp": __import__("datetime").datetime.now().isoformat(),
    }



@router.get("/faq")
def get_faq(accept_language: str = Header("vi")):
    lang = "en" if accept_language and "en" in accept_language.lower() else "vi"
    if lang == "en":
        return {"faqs": FAQ_LIST_EN}
    return {"faqs": FAQ_LIST}


@router.post("/contact")
def submit_contact(form: ContactForm):
    # Trong demo: chỉ lưu và trả về xác nhận
    from datetime import datetime
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from database import _store
    
    contacts = _store.get("contacts") if hasattr(_store._data, "get") else {}
    if "contacts" not in _store._data:
        _store._data["contacts"] = []
    _store._data["contacts"].append({
        **form.model_dump(),
        "submitted_at": datetime.now().isoformat(),
        "status": "pending",
    })
    _store.save()
    
    return {
        "message": f"Cảm ơn {form.name}! Chúng tôi sẽ phản hồi trong vòng 24 giờ. 💌",
        "ticket_id": f"TKT-{len(_store._data['contacts']):04d}",
    }

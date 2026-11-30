"""
Ingredient Analyzer — phân tích thành phần mỹ phẩm đa vùng (Mặt, Tóc & Da đầu, Cơ thể)
"""
import re
from typing import List, Dict, Optional, Any

# Định nghĩa các vùng chăm sóc và tình trạng cụ thể
TARGET_AREAS: Dict[str, Dict[str, Any]] = {
    "face": {
        "vi_name": "Da mặt",
        "en_name": "Face Skincare",
        "conditions": {
            "dry": {"vi_name": "Da khô", "en_name": "Dry skin"},
            "oily": {"vi_name": "Da dầu", "en_name": "Oily skin"},
            "combination": {"vi_name": "Da hỗn hợp", "en_name": "Combination skin"},
            "normal": {"vi_name": "Da thường", "en_name": "Normal skin"},
            "sensitive": {"vi_name": "Da nhạy cảm", "en_name": "Sensitive skin"},
            "acne-prone": {"vi_name": "Da mụn", "en_name": "Acne-prone skin"},
            "mature": {"vi_name": "Da lão hóa", "en_name": "Aging skin"},
        },
    },
    "hair": {
        "vi_name": "Tóc & Da đầu",
        "en_name": "Hair & Scalp",
        "conditions": {
            "dry-damaged": {"vi_name": "Tóc khô xơ & hư tổn", "en_name": "Dry & damaged hair"},
            "oily-scalp": {"vi_name": "Da đầu dầu bết", "en_name": "Oily scalp"},
            "dandruff": {"vi_name": "Da đầu gàu & ngứa", "en_name": "Dandruff & itchy scalp"},
            "color-treated": {"vi_name": "Tóc nhuộm & hóa chất", "en_name": "Color-treated hair"},
            "curly-frizzy": {"vi_name": "Tóc xoăn & xơ rối", "en_name": "Curly & frizzy hair"},
            "hair-loss": {"vi_name": "Tóc thưa rụng & yếu", "en_name": "Thinning & hair loss"},
        },
    },
    "body": {
        "vi_name": "Chăm sóc cơ thể",
        "en_name": "Body Care",
        "conditions": {
            "dry-cracked": {"vi_name": "Da khô ráp & nứt nẻ", "en_name": "Dry & cracked skin"},
            "keratosis-pilaris": {"vi_name": "Viêm nang lông & sần sùi (KP)", "en_name": "Keratosis Pilaris (KP)"},
            "sensitive-eczema": {"vi_name": "Da nhạy cảm & chàm ngứa", "en_name": "Sensitive & eczema-prone"},
            "normal-body": {"vi_name": "Da cơ thể bình thường", "en_name": "Normal body skin"},
        },
    },
}

# Database thành phần mỹ phẩm chuyên sâu đa vùng
INGREDIENT_DB: Dict[str, Dict] = {
    # ─── DƯỠNG ẨM & HÀNG RÀO BẢO VỆ (FACE & BODY) ───
    "hyaluronic acid": {
        "vi_name": "Axit Hyaluronic",
        "function": "Dưỡng ẩm sâu, ngậm nước đa tầng",
        "skin_types": ["dry", "normal", "combination", "oily", "sensitive"],
        "target_areas": ["face", "body", "hair"],
        "condition_matches": ["dry", "dry-cracked", "normal-body", "dry-damaged"],
        "benefits": ["Dưỡng ẩm sâu", "Làm mịn da", "Chống mất nước"],
        "caution": None,
        "category": "humectant",
        "rating": 5,
    },
    "glycerin": {
        "vi_name": "Glycerin",
        "function": "Dưỡng ẩm cơ bản, kéo nước vào da và sợi tóc",
        "skin_types": ["all"],
        "target_areas": ["face", "body", "hair"],
        "condition_matches": ["dry", "normal", "dry-cracked", "normal-body", "dry-damaged"],
        "benefits": ["Dưỡng ẩm", "Mềm da", "Giảm thô ráp"],
        "caution": None,
        "category": "humectant",
        "rating": 5,
    },
    "squalane": {
        "vi_name": "Squalane",
        "function": "Dưỡng ẩm nhẹ, tương thích sinh học cao, không gây bít tắc",
        "skin_types": ["dry", "normal", "oily", "sensitive"],
        "target_areas": ["face", "body"],
        "condition_matches": ["dry", "sensitive", "dry-cracked", "sensitive-eczema"],
        "benefits": ["Dưỡng ẩm nhẹ", "Kháng viêm nhẹ", "Không gây mụn"],
        "caution": None,
        "category": "emollient",
        "rating": 5,
    },
    "panthenol": {
        "vi_name": "Panthenol (Pro-Vitamin B5)",
        "function": "Làm dịu, dưỡng ẩm, phục hồi màng biểu bì da và nang tóc",
        "skin_types": ["all", "sensitive"],
        "target_areas": ["face", "hair", "body"],
        "condition_matches": ["sensitive", "dry", "dry-damaged", "color-treated", "hair-loss", "sensitive-eczema"],
        "benefits": ["Làm dịu kích ứng", "Phục hồi lớp màng bảo vệ", "Dày sợi tóc"],
        "caution": None,
        "category": "soothing",
        "rating": 5,
    },
    "ceramide": {
        "vi_name": "Ceramide",
        "function": "Gắn kết lipid, phục hồi hàng rào bảo vệ da mặt và body",
        "skin_types": ["all", "sensitive", "dry", "eczema-prone"],
        "target_areas": ["face", "body"],
        "condition_matches": ["dry", "sensitive", "dry-cracked", "sensitive-eczema", "keratosis-pilaris"],
        "benefits": ["Khóa ẩm chuyên sâu", "Tái tạo màng lipid", "Giảm ngứa đỏ"],
        "caution": None,
        "category": "barrier-repair",
        "rating": 5,
    },

    # ─── HOẠT CHẤT TRẮNG DA & CHỐNG OXY HÓA ───
    "niacinamide": {
        "vi_name": "Niacinamide (Vitamin B3)",
        "function": "Sáng da, thu nhỏ lỗ chân lông, kiềm dầu, phục hồi màng bảo vệ",
        "skin_types": ["oily", "combination", "normal", "acne-prone"],
        "target_areas": ["face", "body", "hair"],
        "condition_matches": ["oily", "acne-prone", "oily-scalp", "hair-loss", "keratosis-pilaris"],
        "benefits": ["Sáng da", "Thu nhỏ lỗ chân lông", "Kiểm soát dầu nhờn", "Kháng viêm"],
        "caution": "Nồng độ >10% có thể gây đỏ da nhẹ với cơ địa quá nhạy cảm",
        "category": "brightening",
        "rating": 5,
    },
    "vitamin c": {
        "vi_name": "Vitamin C (Ascorbic Acid)",
        "function": "Sáng da, mờ thâm nám, chống gốc tự do, kích thích collagen",
        "skin_types": ["normal", "dry", "combination", "oily"],
        "target_areas": ["face", "body"],
        "condition_matches": ["normal", "combination", "mature"],
        "benefits": ["Mờ thâm mụn", "Sáng đều màu da", "Chống oxy hóa"],
        "caution": "Dễ bị oxy hóa khi gặp nhiệt độ và ánh sáng. Tránh dùng cùng Retinol cùng lúc.",
        "category": "antioxidant",
        "rating": 4,
    },
    "ascorbic acid": {
        "vi_name": "Ascorbic Acid (Vitamin C tinh khiết)",
        "function": "Hoạt chất sáng da chống oxy hóa mạnh mẽ",
        "skin_types": ["normal", "oily", "combination"],
        "target_areas": ["face"],
        "condition_matches": ["normal", "combination", "mature"],
        "benefits": ["Sáng da chuyên sâu", "Chống oxy hóa", "Tăng sinh collagen"],
        "caution": "pH thấp có thể gây châm chích nhẹ lúc mới dùng.",
        "category": "antioxidant",
        "rating": 4,
    },

    # ─── CHỐNG LÃO HÓA & PEPTIDES ───
    "retinol": {
        "vi_name": "Retinol (Vitamin A)",
        "function": "Thúc đẩy chu kỳ tái tạo tế bào, mờ nếp nhăn, trẻ hóa da",
        "skin_types": ["normal", "oily", "combination", "mature"],
        "target_areas": ["face", "body"],
        "condition_matches": ["mature", "oily", "combination"],
        "benefits": ["Xóa mờ nếp nhăn", "Tăng đàn hồi da", "Tái tạo bề mặt da"],
        "caution": "⚠️ Không dùng khi mang thai/cho con bú. Dùng buổi tối và bắt buộc thoa kem chống nắng ban ngày.",
        "category": "anti-aging",
        "rating": 5,
    },
    "retinyl palmitate": {
        "vi_name": "Retinyl Palmitate (Phái sinh Retinol dịu nhẹ)",
        "function": "Chống lão hóa dịu nhẹ, ít kích ứng hơn Retinol",
        "skin_types": ["all", "sensitive"],
        "target_areas": ["face", "body"],
        "condition_matches": ["sensitive", "mature"],
        "benefits": ["Chống oxy hóa", "Trẻ hóa da nhẹ nhàng"],
        "caution": "Dùng buổi tối",
        "category": "anti-aging",
        "rating": 4,
    },
    "peptides": {
        "vi_name": "Peptides",
        "function": "Tín hiệu kích thích collagen, làm săn chắc cơ mặt và nang tóc",
        "skin_types": ["all", "mature"],
        "target_areas": ["face", "hair"],
        "condition_matches": ["mature", "hair-loss", "dry-damaged"],
        "benefits": ["Săn chắc da", "Giảm nếp nhăn sâu", "Củng cố nang tóc"],
        "caution": None,
        "category": "anti-aging",
        "rating": 5,
    },

    # ─── TẨY TẾ BÀO CHẾT (AHA, BHA, UREA) ───
    "salicylic acid": {
        "vi_name": "Salicylic Acid (BHA)",
        "function": "Tan trong dầu, thông thoáng lỗ chân lông, kiềm dầu, giảm vảy gàu",
        "skin_types": ["oily", "acne-prone", "combination"],
        "target_areas": ["face", "hair", "body"],
        "condition_matches": ["oily", "acne-prone", "oily-scalp", "dandruff", "keratosis-pilaris"],
        "benefits": ["Làm sạch sợi bã nhờn", "Kháng khuẩn mụn", "Làm sạch tế bào chết da đầu"],
        "caution": "Có thể gây khô rát nếu dùng quá liều. Cần dưỡng ẩm kèm theo.",
        "category": "exfoliant",
        "rating": 5,
    },
    "glycolic acid": {
        "vi_name": "Glycolic Acid (AHA)",
        "function": "Tẩy da chết hóa học phân tử nhỏ, mờ thâm bề mặt da mặt và cơ thể",
        "skin_types": ["normal", "oily", "combination"],
        "target_areas": ["face", "body"],
        "condition_matches": ["normal", "combination", "mature", "keratosis-pilaris"],
        "benefits": ["Tẩy da chết mịn màng", "Mờ thâm cơ thể/nách", "Cải thiện bề mặt da"],
        "caution": "Tăng độ nhạy cảm với ánh sáng mặt trời. Cần chống nắng kỹ.",
        "category": "exfoliant",
        "rating": 4,
    },
    "lactic acid": {
        "vi_name": "Lactic Acid (AHA dịu nhẹ)",
        "function": "Tẩy da chết nhẹ nhàng đồng thời giữ ẩm tự nhiên cho da",
        "skin_types": ["all", "sensitive", "dry"],
        "target_areas": ["face", "body"],
        "condition_matches": ["dry", "sensitive", "dry-cracked", "keratosis-pilaris"],
        "benefits": ["Mịn màng da sần sùi (KP)", "Dưỡng ẩm tự nhiên", "Dịu nhẹ cho da nhạy cảm"],
        "caution": "Dùng kem chống nắng bảo vệ da.",
        "category": "exfoliant",
        "rating": 5,
    },
    "urea": {
        "vi_name": "Urea",
        "function": "Tiêu sừng, làm mềm vùng da dày chai sần, dưỡng ẩm chuyên sâu",
        "skin_types": ["dry", "normal"],
        "target_areas": ["body", "face"],
        "condition_matches": ["dry-cracked", "keratosis-pilaris", "dry"],
        "benefits": ["Làm mềm gót chân nứt nẻ", "Cải thiện viêm nang lông KP", "Cấp ẩm tầng sâu"],
        "caution": "Nồng độ >20% chỉ nên dùng cho vùng da body dày ráp (gót chân, khuỷu tay).",
        "category": "exfoliant",
        "rating": 5,
    },

    # ─── LÀM DỊU & PHỤC HỒI (CICA, OATMEAL, ALLANTOIN) ───
    "centella asiatica": {
        "vi_name": "Rau má (Centella Asiatica / Cica)",
        "function": "Làm dịu vết đỏ, chống viêm, tăng tốc làm lành vết thương",
        "skin_types": ["all", "sensitive", "acne-prone"],
        "target_areas": ["face", "body"],
        "condition_matches": ["sensitive", "acne-prone", "sensitive-eczema"],
        "benefits": ["Giảm đỏ kích ứng", "Làm lành tổn thương", "Kháng viêm"],
        "caution": None,
        "category": "soothing",
        "rating": 5,
    },
    "colloidal oatmeal": {
        "vi_name": "Yến mạch keo (Colloidal Oatmeal)",
        "function": "Làm dịu ngứa ngáy, phục hồi da chàm, viêm da cơ địa",
        "skin_types": ["sensitive", "dry", "all"],
        "target_areas": ["body", "face"],
        "condition_matches": ["sensitive-eczema", "dry-cracked", "sensitive"],
        "benefits": ["Giảm ngứa chàm viêm da", "Làm dịu kích ứng tức thì", "Bảo vệ màng ẩm da"],
        "caution": None,
        "category": "soothing",
        "rating": 5,
    },
    "avena sativa": {
        "vi_name": "Chiết xuất yến mạch (Avena Sativa)",
        "function": "Chống ngứa, làm dịu vùng da cơ thể bị rát đỏ",
        "skin_types": ["sensitive", "dry", "all"],
        "target_areas": ["body", "face"],
        "condition_matches": ["sensitive-eczema", "dry-cracked"],
        "benefits": ["Làm dịu", "Mềm mịn da", "Kháng kích ứng"],
        "caution": None,
        "category": "soothing",
        "rating": 5,
    },
    "allantoin": {
        "vi_name": "Allantoin",
        "function": "Thúc đẩy tái tạo mô da, làm mềm mịn, chống nứt nẻ",
        "skin_types": ["all", "sensitive"],
        "target_areas": ["body", "face"],
        "condition_matches": ["dry-cracked", "sensitive-eczema", "keratosis-pilaris", "sensitive"],
        "benefits": ["Phục hồi nứt nẻ khô ráp", "Tái tạo biểu bì", "Làm mềm da"],
        "caution": None,
        "category": "soothing",
        "rating": 5,
    },
    "zinc": {
        "vi_name": "Zinc (Kẽm)",
        "function": "Kiểm soát bã nhờn, kháng khuẩn, giảm sưng viêm",
        "skin_types": ["oily", "acne-prone", "combination"],
        "target_areas": ["face", "hair"],
        "condition_matches": ["oily", "acne-prone", "oily-scalp", "dandruff"],
        "benefits": ["Giảm dầu thừa", "Kháng khuẩn mụn", "Làm dịu sưng tấy"],
        "caution": None,
        "category": "sebum-control",
        "rating": 5,
    },

    # ─── DƯỠNG TÓC CHUYÊN SÂU (HAIR CARE & SCALP) ───
    "behentrimonium chloride": {
        "vi_name": "Behentrimonium Chloride",
        "function": "Hoạt chất xả cao cấp, trung hòa điện tích âm, gỡ rối và làm mềm sợi tóc",
        "skin_types": ["all"],
        "target_areas": ["hair"],
        "condition_matches": ["dry-damaged", "curly-frizzy", "color-treated"],
        "benefits": ["Gỡ rối tóc ướt và khô", "Giảm tĩnh điện và xơ rối", "Mềm mượt vượt trội"],
        "caution": "Chỉ dùng cho thân và ngọn tóc, tránh bôi trực tiếp lên sát da đầu nhờn.",
        "category": "hair-conditioning",
        "rating": 5,
    },
    "behentrimonium methosulfate": {
        "vi_name": "Behentrimonium Methosulfate (BTMS)",
        "function": "Chất dưỡng xả dịu nhẹ nguồn gốc thực vật, cực êm cho da đầu và tóc xoăn",
        "skin_types": ["all"],
        "target_areas": ["hair"],
        "condition_matches": ["dry-damaged", "curly-frizzy", "color-treated"],
        "benefits": ["Gỡ rối dịu êm", "Không gây tích tụ nặng tóc", "Mềm mượt sợi tóc"],
        "caution": None,
        "category": "hair-conditioning",
        "rating": 5,
    },
    "cetearyl alcohol": {
        "vi_name": "Cetearyl Alcohol (Cồn béo dưỡng mềm)",
        "function": "Cồn béo tự nhiên làm mềm mượt tóc và da, hoàn toàn KHÔNG gây khô",
        "skin_types": ["all"],
        "target_areas": ["hair", "body", "face"],
        "condition_matches": ["dry-damaged", "curly-frizzy", "dry-cracked", "normal-body"],
        "benefits": ["Làm mềm biểu bì tóc", "Khóa ẩm tự nhiên", "Tạo thể chất mượt mà"],
        "caution": None,
        "category": "emollient",
        "rating": 5,
    },
    "cetyl alcohol": {
        "vi_name": "Cetyl Alcohol (Cồn béo)",
        "function": "Làm mềm mượt sợi tóc và bề mặt da",
        "skin_types": ["all"],
        "target_areas": ["hair", "body", "face"],
        "condition_matches": ["dry-damaged", "dry-cracked"],
        "benefits": ["Mềm tóc", "Dưỡng ẩm", "Không gây khô"],
        "caution": None,
        "category": "emollient",
        "rating": 5,
    },
    "stearyl alcohol": {
        "vi_name": "Stearyl Alcohol",
        "function": "Cồn béo dưỡng mượt biểu bì tóc và màng ẩm cơ thể",
        "skin_types": ["all"],
        "target_areas": ["hair", "body"],
        "condition_matches": ["dry-damaged", "dry-cracked"],
        "benefits": ["Khóa ẩm", "Giảm xơ rối tóc", "Làm mềm da"],
        "caution": None,
        "category": "emollient",
        "rating": 5,
    },
    "argan oil": {
        "vi_name": "Dầu Argan (Argan Oil)",
        "function": "Vàng lỏng Ma-rốc giàu axit béo và Vitamin E phục hồi tóc hư tổn",
        "skin_types": ["dry", "normal"],
        "target_areas": ["hair", "body", "face"],
        "condition_matches": ["dry-damaged", "curly-frizzy", "color-treated", "dry-cracked"],
        "benefits": ["Phục hồi tóc cháy/hư tổn", "Tạo độ bóng khỏe tự nhiên", "Giảm chẻ ngọn", "Chống oxy hóa"],
        "caution": None,
        "category": "emollient",
        "rating": 5,
    },
    "argania spinosa": {
        "vi_name": "Dầu hạt Argan (Argania Spinosa)",
        "function": "Dưỡng bóng tóc, nuôi dưỡng sợi tóc và màng ẩm cơ thể",
        "skin_types": ["dry", "normal"],
        "target_areas": ["hair", "body", "face"],
        "condition_matches": ["dry-damaged", "curly-frizzy", "color-treated"],
        "benefits": ["Bóng mượt tóc", "Giảm xơ rối", "Dưỡng ẩm"],
        "caution": None,
        "category": "emollient",
        "rating": 5,
    },
    "shea butter": {
        "vi_name": "Bơ hạt mỡ (Shea Butter)",
        "function": "Khóa ẩm đậm đặc, hàn gắn ngọn tóc chẻ và làm mềm da nứt nẻ",
        "skin_types": ["dry"],
        "target_areas": ["hair", "body"],
        "condition_matches": ["dry-damaged", "curly-frizzy", "dry-cracked"],
        "benefits": ["Dưỡng ẩm siêu đậm đặc", "Nuôi lọn tóc xoăn vào nếp", "Chống nứt nẻ cơ thể"],
        "caution": "Khá đậm đặc, da mặt dầu mụn nên tránh bôi lên mặt.",
        "category": "emollient",
        "rating": 5,
    },
    "butyrospermum parkii": {
        "vi_name": "Bơ hạt mỡ (Butyrospermum Parkii)",
        "function": "Chiết xuất bơ Shea giàu dưỡng chất phục hồi tóc và body",
        "skin_types": ["dry"],
        "target_areas": ["hair", "body"],
        "condition_matches": ["dry-damaged", "curly-frizzy", "dry-cracked"],
        "benefits": ["Dưỡng ẩm sâu", "Phục hồi lớp màng bảo vệ", "Làm mềm tóc"],
        "caution": None,
        "category": "emollient",
        "rating": 5,
    },
    "hydrolyzed keratin": {
        "vi_name": "Keratin thủy phân",
        "function": "Bổ sung trực tiếp protein cấu thành sợi tóc, lấp đầy các khoảng rỗng hư tổn",
        "skin_types": ["all"],
        "target_areas": ["hair"],
        "condition_matches": ["dry-damaged", "color-treated", "hair-loss"],
        "benefits": ["Tái cấu trúc lõi tóc", "Tăng độ đàn hồi cho tóc", "Giảm gãy rụng do uốn nhuộm"],
        "caution": None,
        "category": "protein",
        "rating": 5,
    },
    "keratin": {
        "vi_name": "Keratin protein",
        "function": "Protein củng cố liên kết sợi tóc, phục hồi độ chắc khỏe",
        "skin_types": ["all"],
        "target_areas": ["hair"],
        "condition_matches": ["dry-damaged", "color-treated"],
        "benefits": ["Phục hồi tóc hư tổn nặng", "Giảm đứt gãy sợi tóc"],
        "caution": None,
        "category": "protein",
        "rating": 5,
    },
    "hydrolyzed quinoa": {
        "vi_name": "Protein hạt Diêm mạch (Quinoa)",
        "function": "Chứa đủ 8 axit amin thiết yếu bảo vệ màu nhuộm và biểu bì sợi tóc",
        "skin_types": ["all"],
        "target_areas": ["hair"],
        "condition_matches": ["color-treated", "dry-damaged"],
        "benefits": ["Bảo vệ và khóa màu tóc nhuộm", "Tăng độ bóng bẩy", "Bảo vệ khỏi nhiệt tạo kiểu"],
        "caution": None,
        "category": "protein",
        "rating": 5,
    },
    "hydrolyzed wheat protein": {
        "vi_name": "Protein lúa mì thủy phân",
        "function": "Thâm nhập vào sợi tóc, làm dày thân tóc và giữ nước",
        "skin_types": ["all"],
        "target_areas": ["hair", "body"],
        "condition_matches": ["dry-damaged", "hair-loss"],
        "benefits": ["Tăng độ phồng bồng bềnh", "Củng cố thân tóc mảnh yếu"],
        "caution": None,
        "category": "protein",
        "rating": 5,
    },
    "hydrolyzed silk": {
        "vi_name": "Protein tơ tằm thủy phân",
        "function": "Tạo màng bảo vệ siêu nhẹ cho tóc bóng mượt như lụa",
        "skin_types": ["all"],
        "target_areas": ["hair"],
        "condition_matches": ["dry-damaged", "curly-frizzy"],
        "benefits": ["Sợi tóc mềm mại như nhung", "Giảm ma sát gãy rụng"],
        "caution": None,
        "category": "protein",
        "rating": 5,
    },
    "polyquaternium-10": {
        "vi_name": "Polyquaternium-10",
        "function": "Polyme cation chống tĩnh điện, hỗ trợ vào nếp lọn tóc",
        "skin_types": ["all"],
        "target_areas": ["hair"],
        "condition_matches": ["curly-frizzy", "dry-damaged"],
        "benefits": ["Chống xơ rối tóc", "Giữ nếp lọn xoăn bồng bềnh", "Mềm mượt nhẹ nhàng"],
        "caution": None,
        "category": "hair-conditioning",
        "rating": 4,
    },
    "polyquaternium-7": {
        "vi_name": "Polyquaternium-7",
        "function": "Chất điều hòa tạo bọt mịn và chống rối cho tóc và sữa tắm",
        "skin_types": ["all"],
        "target_areas": ["hair", "body"],
        "condition_matches": ["curly-frizzy", "normal-body"],
        "benefits": ["Mịn mượt", "Gỡ rối tóc ướt", "Cảm giác êm dịu khi tắm gội"],
        "caution": None,
        "category": "hair-conditioning",
        "rating": 4,
    },
    "biotin": {
        "vi_name": "Biotin (Vitamin B7 / Vitamin H)",
        "function": "Kích thích chuyển hóa protein keratin củng cố nang tóc và móng",
        "skin_types": ["all"],
        "target_areas": ["hair"],
        "condition_matches": ["hair-loss", "dry-damaged"],
        "benefits": ["Kích thích mọc tóc", "Giảm rụng tóc thưa yếu", "Giúp sợi tóc chắc khỏe hơn"],
        "caution": None,
        "category": "active",
        "rating": 5,
    },
    "caffeine": {
        "vi_name": "Caffeine",
        "function": "Tăng cường tuần hoàn máu mao mạch dưới da đầu, kích thích mọc tóc",
        "skin_types": ["all"],
        "target_areas": ["hair", "face", "body"],
        "condition_matches": ["hair-loss", "oily-scalp"],
        "benefits": ["Ngăn chặn hormone DHT gây rụng tóc", "Kích thích nang tóc phát triển", "Giảm bọng mắt"],
        "caution": None,
        "category": "active",
        "rating": 5,
    },
    "rosemary oil": {
        "vi_name": "Tinh dầu Hương thảo (Rosemary)",
        "function": "Được chứng minh tương đương Minoxidil 2% tự nhiên trong kích thích mọc tóc",
        "skin_types": ["all"],
        "target_areas": ["hair"],
        "condition_matches": ["hair-loss", "oily-scalp", "dandruff"],
        "benefits": ["Kích thích mọc tóc rõ rệt", "Tăng mật độ sợi tóc", "Sạch nhờn da đầu"],
        "caution": None,
        "category": "active",
        "rating": 5,
    },
    "rosmarinus officinalis": {
        "vi_name": "Chiết xuất hương thảo (Rosmarinus)",
        "function": "Kháng khuẩn da đầu, kích thích tế bào mầm tóc phát triển",
        "skin_types": ["all"],
        "target_areas": ["hair"],
        "condition_matches": ["hair-loss", "oily-scalp"],
        "benefits": ["Cải thiện lưu thông máu da đầu", "Giảm gãy rụng tóc"],
        "caution": None,
        "category": "active",
        "rating": 5,
    },
    "tea tree oil": {
        "vi_name": "Tinh dầu Tràm trà (Tea Tree)",
        "function": "Kháng nấm men da đầu Malassezia, làm dịu ngứa gàu, kiềm nhờn",
        "skin_types": ["oily", "acne-prone"],
        "target_areas": ["hair", "face"],
        "condition_matches": ["dandruff", "oily-scalp", "acne-prone"],
        "benefits": ["Làm sạch gàu mảng", "Giảm ngứa da đầu", "Kháng nấm và kháng khuẩn"],
        "caution": "Có thể gây cảm giác the mát châm chích nhẹ lúc ban đầu.",
        "category": "active",
        "rating": 5,
    },
    "melaleuca alternifolia": {
        "vi_name": "Chiết xuất tràm trà (Melaleuca)",
        "function": "Thành phần tự nhiên kháng khuẩn và sạch gàu da đầu",
        "skin_types": ["oily"],
        "target_areas": ["hair", "face"],
        "condition_matches": ["dandruff", "oily-scalp"],
        "benefits": ["Sạch sâu chân tóc", "Giảm nhờn bết da đầu"],
        "caution": None,
        "category": "active",
        "rating": 5,
    },
    "zinc pyrithione": {
        "vi_name": "Kẽm Pyrithione (ZPT)",
        "function": "Hoạt chất vàng đặc trị nấm gàu và viêm da tiết bã da đầu",
        "skin_types": ["all"],
        "target_areas": ["hair"],
        "condition_matches": ["dandruff", "oily-scalp"],
        "benefits": ["Tiêu diệt vi nấm gây gàu ngứa", "Giảm bong tróc vảy da đầu"],
        "caution": "Chỉ dùng cho da đầu gàu, tránh dính vào mắt.",
        "category": "active",
        "rating": 5,
    },
    "ketoconazole": {
        "vi_name": "Ketoconazole",
        "function": "Kháng nấm phổ rộng trị gàu dai dẳng",
        "skin_types": ["all"],
        "target_areas": ["hair"],
        "condition_matches": ["dandruff", "oily-scalp"],
        "benefits": ["Đặc trị gàu nặng", "Hết ngứa da đầu"],
        "caution": "Dùng theo liệu trình tuần 1-2 lần.",
        "category": "active",
        "rating": 5,
    },
    "dimethicone": {
        "vi_name": "Silicone Dimethicone",
        "function": "Tạo lớp màng bảo vệ biểu bì tóc khỏi nhiệt máy sấy và khóa ẩm da",
        "skin_types": ["all"],
        "target_areas": ["hair", "face", "body"],
        "condition_matches": ["dry-damaged", "curly-frizzy", "normal-body"],
        "benefits": ["Bảo vệ tóc khỏi nhiệt độ cao", "Mịn mượt sợi tóc tức thì", "Chống xơ rối"],
        "caution": "Nên dùng dầu gội làm sạch định kỳ (clarifying) để tránh tích tụ silicone trên tóc mỏng.",
        "category": "emollient",
        "rating": 4,
    },
    "amodimethicone": {
        "vi_name": "Amodimethicone",
        "function": "Silicone thông minh chỉ bám vào vùng tóc hư tổn mang điện tích âm",
        "skin_types": ["all"],
        "target_areas": ["hair"],
        "condition_matches": ["dry-damaged", "color-treated"],
        "benefits": ["Phục hồi tóc chọn lọc", "Không gây nặng hay xẹp tóc", "Giữ màu tóc"],
        "caution": None,
        "category": "hair-conditioning",
        "rating": 5,
    },
    "coco-caprylate": {
        "vi_name": "Coco-Caprylate",
        "function": "Ester dừa tự nhiên thay thế silicone, làm mượt tóc nhẹ tênh",
        "skin_types": ["all"],
        "target_areas": ["hair", "body", "face"],
        "condition_matches": ["curly-frizzy", "dry-damaged", "normal-body"],
        "benefits": ["Làm mềm tóc tự nhiên", "Thấm nhanh không nhờn dính", "Tạo độ bóng nhẹ"],
        "caution": None,
        "category": "emollient",
        "rating": 5,
    },
    "coconut oil": {
        "vi_name": "Dầu dừa (Coconut Oil)",
        "function": "Giàu axit lauric thâm nhập sâu vào lõi tóc, ngăn mất protein",
        "skin_types": ["dry"],
        "target_areas": ["hair", "body"],
        "condition_matches": ["dry-damaged", "dry-cracked"],
        "benefits": ["Bảo vệ cấu trúc protein sợi tóc", "Dưỡng ẩm da body khô", "Bóng mượt tóc"],
        "caution": "Không nên thoa trực tiếp lên da mặt dễ lên mụn (comedogenic).",
        "category": "emollient",
        "rating": 4,
    },
    "cocos nucifera": {
        "vi_name": "Dầu dừa Cocos Nucifera",
        "function": "Dưỡng tóc và làm mềm da body khô ráp",
        "skin_types": ["dry"],
        "target_areas": ["hair", "body"],
        "condition_matches": ["dry-damaged", "dry-cracked"],
        "benefits": ["Ngừa chẻ ngọn tóc", "Mềm da"],
        "caution": None,
        "category": "emollient",
        "rating": 4,
    },

    # ─── DƯỠNG THỂ CHUYÊN SÂU (BODY CARE) ───
    "cocoa butter": {
        "vi_name": "Bơ Cacao (Cocoa Butter)",
        "function": "Bơ tự nhiên siêu đậm đặc khóa ẩm da body và cải thiện độ đàn hồi",
        "skin_types": ["dry"],
        "target_areas": ["body"],
        "condition_matches": ["dry-cracked", "normal-body"],
        "benefits": ["Khóa ẩm chuyên sâu cho cơ thể", "Cải thiện rạn da và khô nứt", "Mùi thơm ngọt tự nhiên"],
        "caution": None,
        "category": "emollient",
        "rating": 5,
    },
    "theobroma cacao": {
        "vi_name": "Bơ cacao Theobroma Cacao",
        "function": "Bổ sung axit béo nuôi dưỡng làn da cơ thể khô ráp",
        "skin_types": ["dry"],
        "target_areas": ["body"],
        "condition_matches": ["dry-cracked"],
        "benefits": ["Dưỡng ẩm sâu", "Làm mềm da"],
        "caution": None,
        "category": "emollient",
        "rating": 5,
    },
    "jojoba oil": {
        "vi_name": "Dầu Jojoba (Simmondsia Chinensis)",
        "function": "Dầu thực vật có cấu trúc tương đồng bã nhờn người, cân bằng ẩm",
        "skin_types": ["all"],
        "target_areas": ["body", "hair", "face"],
        "condition_matches": ["normal-body", "dry-cracked", "curly-frizzy", "sensitive"],
        "benefits": ["Cân bằng màng ẩm tự nhiên", "Thấm nhanh không rít", "Làm mềm mịn da và tóc"],
        "caution": None,
        "category": "emollient",
        "rating": 5,
    },
    "simmondsia chinensis": {
        "vi_name": "Dầu Jojoba Simmondsia Chinensis",
        "function": "Cân bằng độ ẩm cho da và tóc",
        "skin_types": ["all"],
        "target_areas": ["body", "hair", "face"],
        "condition_matches": ["normal-body", "dry-cracked"],
        "benefits": ["Dưỡng ẩm", "Bảo vệ màng tế bào"],
        "caution": None,
        "category": "emollient",
        "rating": 5,
    },

    # ─── BẢO VỆ & CHỐNG NẮNG ───
    "spf": {
        "vi_name": "Màng lọc chống nắng (SPF)",
        "function": "Bảo vệ da khỏi tia cực tím UVA / UVB",
        "skin_types": ["all"],
        "target_areas": ["face", "body"],
        "condition_matches": ["normal", "dry", "oily", "combination", "sensitive", "mature", "normal-body"],
        "benefits": ["Chống bỏng rát và thâm sạm", "Ngăn ngừa lão hóa sớm do ánh nắng"],
        "caution": "Cần thoa lại sau mỗi 2-3 tiếng khi hoạt động ngoài trời.",
        "category": "sun-protection",
        "rating": 5,
    },

    # ─── CẢNH BÁO / DUNG MÔI / PHỤ GIA ───
    "fragrance": {
        "vi_name": "Fragrance / Parfum (Hương liệu)",
        "function": "Tạo mùi thơm quyến rũ cho sản phẩm",
        "skin_types": ["normal", "oily"],
        "target_areas": ["face", "body", "hair"],
        "condition_matches": ["normal", "normal-body"],
        "benefits": ["Hương thơm thư giãn dễ chịu"],
        "caution": "⚠️ Có thể gây kích ứng với làn da nhạy cảm, viêm da cơ địa hoặc da đang điều trị mụn nặng.",
        "category": "fragrance",
        "rating": 2,
    },
    "alcohol": {
        "vi_name": "Alcohol Denat / Cồn khô",
        "function": "Dung môi giúp kem thấm nhanh ráo mịn, kiềm dầu tức thì",
        "skin_types": ["oily"],
        "target_areas": ["face", "body", "hair"],
        "condition_matches": ["oily", "oily-scalp"],
        "benefits": ["Thấm khô nhanh ráo", "Kháng khuẩn"],
        "caution": "⚠️ Khi dùng nồng độ cao trong thời gian dài có thể làm tổn thương màng ẩm tự nhiên, gây khô căng.",
        "category": "solvent",
        "rating": 2,
    },
    "parabens": {
        "vi_name": "Parabens (Chất bảo quản)",
        "function": "Ngăn chặn vi khuẩn và nấm mốc phát triển",
        "skin_types": ["normal", "oily"],
        "target_areas": ["face", "body", "hair"],
        "condition_matches": ["normal"],
        "benefits": ["Kéo dài tuổi thọ và độ ổn định của sản phẩm"],
        "caution": "⚠️ Gây tranh cãi về khả năng kích ứng da nhạy cảm. Nhiều dòng sản phẩm hiện đại đã chuyển sang Paraben-free.",
        "category": "preservative",
        "rating": 2,
    },
}

# Cảnh báo kết hợp thành phần
COMBINATION_WARNINGS = [
    {
        "ingredients": ["vitamin c", "retinol"],
        "warning": "⚠️ Vitamin C + Retinol: Nên dùng riêng biệt (Vitamin C buổi sáng, Retinol buổi tối để tránh tương tác pH và kích ứng).",
        "severity": "medium",
    },
    {
        "ingredients": ["vitamin c", "niacinamide"],
        "warning": "ℹ️ Vitamin C + Niacinamide: Có thể làm giảm hiệu quả một chút ở dạng thuần Acid L-Ascorbic, nhưng công nghệ hiện đại dùng an toàn.",
        "severity": "low",
    },
    {
        "ingredients": ["retinol", "glycolic acid"],
        "warning": "⚠️ Retinol + Glycolic Acid (AHA): Tránh kết hợp cùng thời điểm — nguy cơ bào mòn da và kích ứng đỏ rát cao!",
        "severity": "high",
    },
    {
        "ingredients": ["retinol", "salicylic acid"],
        "warning": "⚠️ Retinol + Salicylic Acid (BHA): Tránh thoa chồng lớp cùng lúc — dễ gây bùng phát kích ứng và khô căng da.",
        "severity": "high",
    },
    {
        "ingredients": ["glycolic acid", "salicylic acid"],
        "warning": "⚠️ AHA + BHA nồng độ cao cùng lúc: Dễ gây quá tải cho biểu bì da. Nên dùng xen kẽ cách ngày.",
        "severity": "medium",
    },
]

SKIN_TYPE_MAP = {
    "dry": "Da khô",
    "oily": "Da dầu",
    "combination": "Da hỗn hợp",
    "normal": "Da thường",
    "sensitive": "Da nhạy cảm",
    "acne-prone": "Da mụn",
    "mature": "Da lão hóa",
    "all": "Mọi loại da",
}


def detect_target_area(category: Optional[str]) -> str:
    """Tự động suy luận target area từ category của sản phẩm"""
    if not category:
        return "face"
    cat_lower = category.lower()
    if any(k in cat_lower for k in ["hair", "shampoo", "conditioner", "scalp", "curling", "dry shampoo"]):
        return "hair"
    if any(k in cat_lower for k in ["body", "bath", "shower", "scrub", "deodorant", "hand cream", "foot cream", "body lotion", "body wash"]):
        return "body"
    return "face"


def parse_ingredient_list(raw_text: str) -> List[str]:
    """Tách danh sách ingredients từ text thô (hỗ trợ dấu phẩy, chấm phẩy, xuống dòng)"""
    if not raw_text:
        return []
    # Loại bỏ tiền tố hay gặp như "Ingredients:", "Thành phần:"
    cleaned_text = re.sub(r'^(ingredients|thành phần)\s*:\s*', '', raw_text.strip(), flags=re.IGNORECASE)
    parts = re.split(r"[,;|\n]+", cleaned_text.lower())
    result = []
    for item in parts:
        trimmed = item.strip().strip('.')
        if len(trimmed) >= 2:
            result.append(trimmed)
    return result


def analyze_ingredient(ingredient: str) -> Optional[Dict]:
    """Tra cứu thông tin một thành phần trong INGREDIENT_DB"""
    ing_lower = ingredient.lower().strip()
    # 1. Exact match
    if ing_lower in INGREDIENT_DB:
        info = dict(INGREDIENT_DB[ing_lower])
        return {"name": ingredient, **info}
    
    # 2. Key contains in ing_lower
    for key, val in INGREDIENT_DB.items():
        if key in ing_lower or ing_lower in key:
            info = dict(val)
            return {"name": ingredient, **info}
            
    return None


def analyze_ingredients_list(
    ingredients: List[str],
    target_area: str = "face",
    condition: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Phân tích toàn bộ danh sách ingredients theo phân vùng mục tiêu (Mặt, Tóc, Body).
    Hỗ trợ tính toán độ phù hợp theo từng tình trạng da/tóc.
    """
    if target_area not in TARGET_AREAS:
        target_area = "face"

    known = []
    unknown = []
    all_benefits = []
    all_cautions = []
    categories = {}

    for ing in ingredients:
        info = analyze_ingredient(ing)
        if info:
            # Gán nhãn an toàn
            rating = info.get("rating", 4)
            if rating >= 4 and not info.get("caution"):
                info["safety"] = "safe"
            elif rating == 3 or (rating >= 4 and info.get("caution")):
                info["safety"] = "warning"
            else:
                info["safety"] = "danger"

            known.append(info)
            all_benefits.extend(info.get("benefits", []))
            if info.get("caution"):
                all_cautions.append({
                    "ingredient": ing,
                    "caution": info["caution"],
                    "message": f"{info.get('vi_name', ing)}: {info['caution']}"
                })
            cat = info.get("category", "other")
            categories[cat] = categories.get(cat, 0) + 1
        else:
            unknown.append(ing)

    # Kiểm tra cảnh báo kết hợp
    combination_warnings = []
    detected_keys = set()
    for ing in ingredients:
        for key in INGREDIENT_DB:
            if key in ing.lower():
                detected_keys.add(key)

    for warning_rule in COMBINATION_WARNINGS:
        rule_ings = set(warning_rule["ingredients"])
        if rule_ings.issubset(detected_keys):
            combination_warnings.append({
                "warning": warning_rule["warning"],
                "message": warning_rule["warning"],
                "severity": warning_rule["severity"],
                "ingredients_involved": warning_rule["ingredients"],
                "combination": warning_rule["ingredients"],
            })

    # Tính độ tương thích theo tình trạng (Condition Compatibility) của vùng mục tiêu
    target_info = TARGET_AREAS[target_area]
    area_conditions = target_info["conditions"]
    condition_scores: Dict[str, int] = {k: 0 for k in area_conditions.keys()}
    condition_max_possible = max(len(known), 1)

    for info in known:
        c_matches = info.get("condition_matches", [])
        for c in c_matches:
            if c in condition_scores:
                condition_scores[c] += 1

    # Chuẩn hóa phần trăm tương thích (0-100%)
    skin_compatibility: Dict[str, int] = {}
    compatible_list = []
    for cond_key, label_dict in area_conditions.items():
        raw_score = condition_scores[cond_key]
        # Tính tỷ lệ tương thích logic
        pct = min(100, int((raw_score / max(1, min(len(known), 4))) * 100))
        if raw_score == 0 and len(known) > 0:
            pct = 40  # Mức trung hòa nếu không có thành phần đối kháng
        skin_compatibility[cond_key] = pct
        compatible_list.append({
            "key": cond_key,
            "vi_name": label_dict["vi_name"],
            "en_name": label_dict["en_name"],
            "score": pct,
        })

    # Sắp xếp tình trạng phù hợp nhất
    compatible_list.sort(key=lambda x: -x["score"])
    best_for_keys = [c["key"] for c in compatible_list if c["score"] >= 60][:3]
    if not best_for_keys and compatible_list:
        best_for_keys = [compatible_list[0]["key"]]

    # Gán suitable_skin_types trên từng ingredient card
    for info in known:
        c_matches = info.get("condition_matches", [])
        info["suitable_skin_types"] = [
            area_conditions[c]["vi_name"] for c in c_matches if c in area_conditions
        ]

    # Đánh giá riêng nếu người dùng chọn condition cụ thể
    condition_evaluation = None
    if condition and condition in area_conditions:
        cond_meta = area_conditions[condition]
        matched_ings = [
            i["name"] for i in known if condition in i.get("condition_matches", [])
        ]
        has_contraindications = any(
            w["severity"] == "high" for w in combination_warnings
        )
        is_suitable = len(matched_ings) > 0 and not has_contraindications
        condition_evaluation = {
            "condition": condition,
            "condition_name": cond_meta["vi_name"],
            "is_suitable": is_suitable,
            "matched_ingredients": matched_ings,
            "score": skin_compatibility.get(condition, 50),
        }

    # Overall safety score
    avg_rating = sum(i.get("rating", 3) for i in known) / len(known) if known else 4.0
    high_warnings = sum(1 for w in combination_warnings if w["severity"] == "high")
    med_warnings = sum(1 for w in combination_warnings if w["severity"] == "medium")
    safety_score = max(1.0, min(5.0, avg_rating - (high_warnings * 1.5) - (med_warnings * 0.5)))

    # Tạo tóm tắt chuyên gia (Summary)
    known_len = len(known)
    if known_len == 0:
        summary = "Công thức chưa có thành phần nào trong cơ sở dữ liệu nhận dạng nhanh."
    elif safety_score >= 4.2:
        summary = f"Công thức có độ lành tính cao ({round(safety_score, 1)}/5), giàu hoạt chất nuôi dưỡng dành cho {target_info['vi_name']}."
    elif safety_score >= 3.0:
        summary = f"Công thức khá an toàn ({round(safety_score, 1)}/5), tuy nhiên có chứa thành phần cần lưu ý hoặc hương liệu."
    else:
        summary = f"Công thức cần thận trọng ({round(safety_score, 1)}/5), có hoạt chất mạnh hoặc tương tác cần giãn cách thời gian sử dụng."

    return {
        "total_ingredients": len(ingredients),
        "identified_count": len(known),
        "identified": known,
        "identified_ingredients": known,
        "unknown_count": len(unknown),
        "unknown": unknown[:15],
        "unknown_ingredients": unknown[:15],
        "benefits": list(set(all_benefits)),
        "cautions": all_cautions,
        "combination_warnings": combination_warnings,
        "categories": categories,
        "compatible_skin_types": compatible_list,
        "skin_compatibility": skin_compatibility,
        "best_for_skin_types": best_for_keys,
        "safety_score": round(safety_score, 1),
        "summary": summary,
        "target_area": target_area,
        "target_area_info": target_info,
        "condition_evaluation": condition_evaluation,
    }


# Skincare chatbot responses
CHATBOT_RESPONSES = {
    "greeting": [
        "Xin chào! Tôi là BeautyAI Assistant 💄 Tôi có thể giúp bạn về mỹ phẩm chăm sóc da mặt, chăm sóc tóc & da đầu và dưỡng thể toàn thân!",
        "Chào bạn! Hãy hỏi tôi bất cứ điều gì về thành phần, routine da, tóc và cơ thể nhé! 🌸",
    ],
    "dry_skin": [
        "Da khô cần cấp nước và khóa ẩm đủ tầng! Gợi ý:\n• Tìm sản phẩm có **Hyaluronic Acid**, **Glycerin**, **Ceramide**, **Squalane**\n• Tránh xa cồn khô (**Alcohol Denat**) và hương liệu đậm\n• Dùng kem dưỡng đậm đặc dạng cream khóa ẩm 2 lần/ngày.",
    ],
    "oily_skin": [
        "Da dầu cần cân bằng bã nhờn mà không làm khô da! Gợi ý:\n• Tìm sản phẩm chứa **Niacinamide**, **Salicylic Acid (BHA)**, **Zinc**\n• Dùng moisturizer dạng gel mỏng nhẹ, không gây bít tắc (non-comedogenic)\n• Không bỏ qua dưỡng ẩm — da thiếu nước sẽ càng tiết dầu bù trừ!",
    ],
    "acne": [
        "Mụn cần được làm sạch sâu và kháng viêm đúng cách:\n• **Salicylic Acid (BHA)**: tan trong dầu, làm sạch sâu lỗ chân lông\n• **Niacinamide**: kháng viêm, mờ vết thâm sau mụn\n• **Centella Asiatica (Rau má)**: làm dịu nốt mụn đỏ sưng tấy\n• Không tự ý nặn mụn để tránh sẹo thâm!",
    ],
    "anti_aging": [
        "Chống lão hóa toàn diện:\n• **Retinol**: tiêu chuẩn vàng kích thích sản sinh collagen, dùng buổi tối\n• **Vitamin C**: chống oxy hóa mạnh, mờ nám, dùng buổi sáng trước kem chống nắng\n• **Peptides**: củng cố độ săn chắc và đàn hồi\n• Bắt buộc dùng **kem chống nắng SPF 30+** mỗi ngày!",
    ],
    "hair_care": [
        "Chăm sóc tóc & phục hồi hư tổn:\n• Tóc khô xơ uốn nhuộm: Tìm **Keratin**, **Argan Oil**, **Shea Butter**, **Behentrimonium Chloride**\n• Da đầu gàu ngứa: Tìm **Tea Tree Oil**, **Zinc Pyrithione**, **Salicylic Acid**\n• Tóc rụng thưa: Tìm **Biotin**, **Caffeine**, **Rosemary Oil** kích thích mọc tóc.",
    ],
    "body_care": [
        "Chăm sóc cơ thể & viêm nang lông:\n• Da sần sùi, viêm nang lông (KP): Dùng **Urea 10%**, **Lactic Acid (AHA)**, **Salicylic Acid**\n• Da khô nứt nẻ: Dùng **Shea Butter**, **Cocoa Butter**, **Ceramide**\n• Da cơ địa nhạy cảm: Dùng **Colloidal Oatmeal (Yến mạch keo)** làm dịu ngứa tức thì.",
    ],
    "sunscreen": [
        "Kem chống nắng là bước bảo vệ tối quan trọng:\n• Dùng SPF 30+ hàng ngày, kể cả khi làm việc trong nhà hoặc trời râm\n• Thoa lại mỗi 2 tiếng khi ra ngoài trời hoặc đổ nhiều mồ hôi\n• Thoa đều cho cả da mặt, cổ và các vùng da cơ thể hở!",
    ],
    "sensitive_skin": [
        "Da nhạy cảm cần tối giản và làm dịu:\n• Ưu tiên **Centella Asiatica**, **Panthenol (B5)**, **Ceramide**, **Colloidal Oatmeal**\n• Tránh hương liệu (Fragrance), cồn khô, và tẩy da chết nồng độ cao\n• Luôn patch-test ở vùng xương hàm trước khi dùng diện rộng.",
    ],
    "routine": [
        "Routine chăm sóc da tiêu chuẩn:\n\n**Buổi sáng:**\n1. Sữa rửa mặt dịu nhẹ\n2. Toner cấp ẩm\n3. Serum (Vitamin C hoặc Niacinamide)\n4. Kem dưỡng ẩm mỏng nhẹ\n5. **Kem chống nắng SPF 30+** (bắt buộc!)\n\n**Buổi tối:**\n1. Tẩy trang sạch dầu nhờn\n2. Sữa rửa mặt\n3. Toner\n4. Serum đặc trị (Retinol / AHA-BHA / B5)\n5. Kem khóa ẩm ban đêm.",
    ],
    "default": [
        "Tôi sẵn sàng hỗ trợ bạn về làm đẹp! Bạn có thể hỏi tôi về:\n• Chăm sóc da mặt (da khô, dầu, mụn, lão hóa...)\n• Chăm sóc tóc & da đầu (gàu, khô xơ, rụng tóc...)\n• Dưỡng thể (viêm nang lông KP, nứt nẻ, chàm...)\n• Tra cứu thành phần mỹ phẩm cụ thể (Niacinamide, Keratin, Urea...)",
    ],
}


CHATBOT_RESPONSES_EN = {
    "greeting": [
        "Hello! I am your BeautyAI Assistant 💄 I can guide you through skincare, haircare & scalp health, and body wellness!",
        "Hi there! Feel free to ask me anything about cosmetic ingredients, hair recovery, or skin routines! 🌸",
    ],
    "dry_skin": [
        "Dry skin needs multi-layer hydration! Recommendations:\n• Look for **Hyaluronic Acid**, **Glycerin**, **Ceramide**, **Squalane**\n• Avoid drying **Alcohol Denat** and strong fragrance\n• Use a rich barrier cream twice daily to lock in moisture.",
    ],
    "oily_skin": [
        "Oily skin requires sebum balance without stripping the moisture barrier:\n• Look for **Niacinamide**, **Salicylic Acid (BHA)**, and **Zinc**\n• Use lightweight, oil-free gel moisturizers\n• Never skip hydration — dehydrated skin compensates by producing more sebum!",
    ],
    "acne": [
        "Acne management essentials:\n• **Salicylic Acid (BHA)**: oil-soluble exfoliant that purges clogged pores\n• **Niacinamide**: calms redness and fades post-blemish pigmentation\n• **Centella Asiatica (Cica)**: accelerates soothing of inflamed blemishes\n• Avoid popping blemishes to prevent scarring!",
    ],
    "anti_aging": [
        "Comprehensive anti-aging approach:\n• **Retinol**: gold standard for cell renewal and collagen synthesis (nighttime)\n• **Vitamin C**: potent antioxidant against UV damage and pigmentation (morning)\n• **Peptides**: firms facial contour and restores bounce\n• Daily broad-spectrum **SPF 30+ sunscreen** is indispensable!",
    ],
    "hair_care": [
        "Hair & scalp rehabilitation:\n• Dry & damaged: look for **Hydrolyzed Keratin**, **Argan Oil**, **Shea Butter**, **Behentrimonium Chloride**\n• Dandruff & itchy scalp: search for **Tea Tree Oil**, **Zinc Pyrithione**, **Salicylic Acid**\n• Hair thinning: look for **Biotin**, **Caffeine**, and **Rosemary Oil**.",
    ],
    "body_care": [
        "Body wellness & Keratosis Pilaris (KP):\n• Rough skin / KP: use **Urea 10%**, **Lactic Acid (AHA)**, **Salicylic Acid**\n• Dry cracked skin: use **Shea Butter**, **Cocoa Butter**, **Ceramide**\n• Eczema / itching: look for **Colloidal Oatmeal** to relieve irritation rapidly.",
    ],
    "sunscreen": [
        "Sunscreen is your #1 daily shield:\n• Apply SPF 30+ every single morning, rain or shine\n• Reapply every 2 hours when exposed to direct daylight\n• Cover your face, neck, ears, and exposed body parts!",
    ],
    "sensitive_skin": [
        "Sensitive skin thrives on gentle, soothing routines:\n• Seek **Centella Asiatica**, **Panthenol (B5)**, **Ceramide**, **Colloidal Oatmeal**\n• Steer clear of synthetic fragrances and aggressive exfoliants\n• Always patch-test new formulas before full application.",
    ],
    "routine": [
        "Standard balanced routine:\n\n**Morning:**\n1. Gentle Cleanser\n2. Hydrating Toner\n3. Active Serum (Vitamin C or Niacinamide)\n4. Lightweight Moisturizer\n5. **Broad-Spectrum Sunscreen SPF 30+**\n\n**Evening:**\n1. Makeup Remover / Oil Cleanser\n2. Gentle Cleanser\n3. Balancing Toner\n4. Targeted Treatment (Retinol / AHA-BHA / B5)\n5. Nourishing Night Moisturizer.",
    ],
    "default": [
        "I am ready to help you with beauty science! You can ask about:\n• Facial skin types (dry, oily, acne-prone, aging...)\n• Hair & scalp concerns (dandruff, damaged hair, hair loss...)\n• Body care (Keratosis Pilaris, dry cracked skin...)\n• Ingredient lookup (Niacinamide, Keratin, Urea, Argan Oil...)",
    ],
}

TRANSLATIONS_EN = {
    # Names
    "axit hyaluronic": "Hyaluronic Acid",
    "glycerin": "Glycerin",
    "squalane": "Squalane",
    "panthenol (pro-vitamin b5)": "Panthenol (Pro-Vitamin B5)",
    "niacinamide (vitamin b3)": "Niacinamide (Vitamin B3)",
    "vitamin c (ascorbic acid)": "Vitamin C (Ascorbic Acid)",
    "ascorbic acid (vitamin c tinh khiết)": "Ascorbic Acid (Pure Vitamin C)",
    "retinol (vitamin a)": "Retinol (Vitamin A)",
    "retinyl palmitate (phái sinh retinol dịu nhẹ)": "Retinyl Palmitate (Mild Retinol)",
    "peptides": "Peptides",
    "salicylic acid (bha)": "Salicylic Acid (BHA)",
    "glycolic acid (aha)": "Glycolic Acid (AHA)",
    "lactic acid (aha dịu nhẹ)": "Lactic Acid (Gentle AHA)",
    "urea": "Urea",
    "ceramide": "Ceramide",
    "rau má (centella asiatica / cica)": "Centella Asiatica (Cica)",
    "yến mạch keo (colloidal oatmeal)": "Colloidal Oatmeal",
    "chiết xuất yến mạch (avena sativa)": "Avena Sativa (Oat Extract)",
    "allantoin": "Allantoin",
    "zinc (kẽm)": "Zinc",
    "behentrimonium chloride": "Behentrimonium Chloride",
    "behentrimonium methosulfate (btms)": "Behentrimonium Methosulfate (BTMS)",
    "cetearyl alcohol (cồn béo dưỡng mềm)": "Cetearyl Alcohol (Fatty Alcohol)",
    "cetyl alcohol (cồn béo)": "Cetyl Alcohol",
    "stearyl alcohol": "Stearyl Alcohol",
    "dầu argan (argan oil)": "Argan Oil",
    "dầu hạt argan (argania spinosa)": "Argania Spinosa Kernel Oil",
    "bơ hạt mỡ (shea butter)": "Shea Butter",
    "bơ hạt mỡ (butyrospermum parkii)": "Butyrospermum Parkii Butter",
    "keratin thủy phân": "Hydrolyzed Keratin",
    "keratin protein": "Keratin Protein",
    "protein hạt diêm mạch (quinoa)": "Hydrolyzed Quinoa",
    "protein lúa mì thủy phân": "Hydrolyzed Wheat Protein",
    "protein tơ tằm thủy phân": "Hydrolyzed Silk",
    "polyquaternium-10": "Polyquaternium-10",
    "polyquaternium-7": "Polyquaternium-7",
    "biotin (vitamin b7 / vitamin h)": "Biotin (Vitamin B7)",
    "caffeine": "Caffeine",
    "tinh dầu hương thảo (rosemary)": "Rosemary Oil",
    "chiết xuất hương thảo (rosmarinus)": "Rosemary Extract",
    "tinh dầu tràm trà (tea tree)": "Tea Tree Oil",
    "chiết xuất tràm trà (melaleuca)": "Melaleuca Alternifolia Extract",
    "kẽm pyrithione (zpt)": "Zinc Pyrithione (ZPT)",
    "ketoconazole": "Ketoconazole",
    "silicone dimethicone": "Dimethicone Silicone",
    "amodimethicone": "Amodimethicone",
    "coco-caprylate": "Coco-Caprylate",
    "dầu dừa (coconut oil)": "Coconut Oil",
    "dầu dừa cocos nucifera": "Cocos Nucifera Oil",
    "bơ cacao (cocoa butter)": "Cocoa Butter",
    "bơ cacao theobroma cacao": "Theobroma Cacao Seed Butter",
    "dầu jojoba (simmondsia chinensis)": "Jojoba Oil",
    "dầu jojoba simmondsia chinensis": "Simmondsia Chinensis Seed Oil",
    "màng lọc chống nắng (spf)": "Sunscreen Filter (SPF)",
    "fragrance / parfum (hương liệu)": "Fragrance / Parfum",
    "alcohol denat / cồn khô": "Alcohol Denat",
    "parabens (chất bảo quản)": "Parabens",

    # Functions
    "dưỡng ẩm sâu, ngậm nước đa tầng": "Deeply hydrates, multi-depth moisture retention",
    "dưỡng ẩm cơ bản, kéo nước vào da và sợi tóc": "Essential hydration, binds water into skin and hair shafts",
    "dưỡng ẩm nhẹ, tương thích sinh học cao, không gây bít tắc": "Biocompatible lightweight moisture, non-comedogenic",
    "làm dịu, dưỡng ẩm, phục hồi màng biểu bì da và nang tóc": "Calms, moisturizes, repairs skin barrier and hair follicles",
    "gắn kết lipid, phục hồi hàng rào bảo vệ da mặt và body": "Replenishes skin lipids, fortifies face and body moisture barrier",
    "sáng da, thu nhỏ lỗ chân lông, kiềm dầu, phục hồi màng bảo vệ": "Brightens, refines pores, balances sebum, strengthens barrier",
    "sáng da, mờ thâm nám, chống gốc tự do, kích thích collagen": "Brightens tone, fades dark spots, shields free radicals, boosts collagen",
    "hoạt chất sáng da chống oxy hóa mạnh mẽ": "Potent brightening and antioxidant action",
    "thúc đẩy chu kỳ tái tạo tế bào, mờ nếp nhăn, trẻ hóa da": "Accelerates cellular turnover, smoothes fine lines, renews texture",
    "chống lão hóa dịu nhẹ, ít kích ứng hơn retinol": "Gentle age-defying support, lower irritation than retinol",
    "tín hiệu kích thích collagen, làm săn chắc cơ mặt và nang tóc": "Peptide signaling for collagen production, firms skin and hair roots",
    "tan trong dầu, thông thoáng lỗ chân lông, kiềm dầu, giảm vảy gàu": "Oil-soluble exfoliant, decongests pores, controls sebum and scalp flakes",
    "tẩy da chết hóa học phân tử nhỏ, mờ thâm bề mặt da mặt và cơ thể": "Micro-molecular AHA peel, clears superficial discoloration on face and body",
    "tẩy da chết nhẹ nhàng đồng thời giữ ẩm tự nhiên cho da": "Gentle resurfacing while preserving natural skin moisture",
    "tiêu sừng, làm mềm vùng da dày chai sần, dưỡng ẩm chuyên sâu": "Keratolytic action, softens rough thickened calluses, intensive hydration",
    "làm dịu vết đỏ, chống viêm, tăng tốc làm lành vết thương": "Soothes erythema, anti-inflammatory, speeds skin repair",
    "làm dịu ngứa ngáy, phục hồi da chàm, viêm da cơ địa": "Relieves itch, restores barrier in eczema and atopic conditions",
    "chống ngứa, làm dịu vùng da cơ thể bị rát đỏ": "Anti-itch, calms irritated body skin",
    "thúc đẩy tái tạo mô da, làm mềm mịn, chống nứt nẻ": "Stimulates tissue repair, smoothes texture, combats cracking",
    "kiểm soát bã nhờn, kháng khuẩn, giảm sưng viêm": "Regulates sebum, antibacterial, alleviates inflammation",
    "hoạt chất xả cao cấp, trung hòa điện tích âm, gỡ rối và làm mềm sợi tóc": "Premium detangler, neutralizes static charges, leaves hair silky smooth",
    "chất dưỡng xả dịu nhẹ nguồn gốc thực vật, cực êm cho da đầu và tóc xoăn": "Plant-derived mild conditioner, ideal for sensitive scalp and curly hair",
    "cồn béo tự nhiên làm mềm mượt tóc và da, hoàn toàn không gây khô": "Natural fatty alcohol that softens hair and skin, non-drying",
    "làm mềm mượt sợi tóc và bề mặt da": "Softens hair strands and skin surface",
    "cồn béo dưỡng mượt biểu bì tóc và màng ẩm cơ thể": "Fatty alcohol that conditions hair cuticle and body barrier",
    "vàng lỏng ma-rốc giàu axit béo và vitamin e phục hồi tóc hư tổn": "Liquid gold rich in fatty acids and Vitamin E to restore damaged hair",
    "dưỡng bóng tóc, nuôi dưỡng sợi tóc và màng ẩm cơ thể": "Adds lustrous shine, nourishes hair strands and body skin",
    "khóa ẩm đậm đặc, hàn gắn ngọn tóc chẻ và làm mềm da nứt nẻ": "Ultra-rich sealant, seals split ends and conditions dry cracked skin",
    "chiết xuất bơ shea giàu dưỡng chất phục hồi tóc và body": "Nutrient-dense Shea extract repairing hair and body",
    "bổ sung trực tiếp protein cấu thành sợi tóc, lấp đầy các khoảng rỗng hư tổn": "Replenishes native keratin, fills structural micro-gaps in damaged hair",
    "protein củng cố liên kết sợi tóc, phục hồi độ chắc khỏe": "Protein fortifying hair bonds and resilience",
    "chứa đủ 8 axit amin thiết yếu bảo vệ màu nhuộm và biểu bì sợi tóc": "Complete amino acid profile shielding color treatment and cuticles",
    "thâm nhập vào sợi tóc, làm dày thân tóc và giữ nước": "Penetrates cortex, plumps strand diameter and retains moisture",
    "tạo màng bảo vệ siêu nhẹ cho tóc bóng mượt như lụa": "Featherlight protective film giving silk-like gloss",
    "polyme cation chống tĩnh điện, hỗ trợ vào nếp lọn tóc": "Cationic polymer taming flyaways and defining curls",
    "chất điều hòa tạo bọt mịn và chống rối cho tóc và sữa tắm": "Conditioning agent creating velvety lather and wet detangling",
    "kích thích chuyển hóa protein keratin củng cố nang tóc và móng": "Metabolizes keratin synthesis for robust hair follicles and nails",
    "tăng cường tuần hoàn máu mao mạch dưới da đầu, kích thích mọc tóc": "Boosts scalp microcirculation and invigorates hair follicles",
    "được chứng minh tương đương minoxidil 2% tự nhiên trong kích thích mọc tóc": "Clinically supported botanical stimulating healthy hair density",
    "kháng khuẩn da đầu, kích thích tế bào mầm tóc phát triển": "Purifies scalp microflora, fosters active dermal papilla cells",
    "kháng nấm men da đầu malassezia, làm dịu ngứa gàu, kiềm nhờn": "Targets Malassezia dandruff yeast, calms scalp itch and controls oil",
    "thành phần tự nhiên kháng khuẩn và sạch gàu da đầu": "Botanical antimicrobial cleansing scalp and roots",
    "hoạt chất vàng đặc trị nấm gàu và viêm da tiết bã da đầu": "Gold standard active against stubborn dandruff and seborrhea",
    "kháng nấm phổ rộng trị gàu dai dẳng": "Broad-spectrum antifungal addressing persistent flake build-up",
    "tạo lớp màng bảo vệ biểu bì tóc khỏi nhiệt máy sấy và khóa ẩm da": "Protective shield against styling heat and locks in skin moisture",
    "silicone thông minh chỉ bám vào vùng tóc hư tổn mang điện tích âm": "Smart targeted conditioning that deposits only on damaged hair zones",
    "ester dừa tự nhiên thay thế silicone, làm mượt tóc nhẹ tênh": "Natural coconut-derived silicone alternative with weightless slip",
    "giàu axit lauric thâm nhập sâu vào lõi tóc, ngăn mất protein": "Lauric acid-rich oil penetrating cortex to prevent protein loss",
    "dưỡng tóc và làm mềm da body khô ráp": "Nourishes hair and softens dry body skin",
    "bơ tự nhiên siêu đậm đặc khóa ẩm da body và cải thiện độ đàn hồi": "Ultra-rich butter sealing body hydration and enhancing suppleness",
    "bổ sung axit béo nuôi dưỡng làn da cơ thể khô ráp": "Replenishes essential fatty acids for parched body skin",
    "dầu thực vật có cấu trúc tương đồng bã nhờn người, cân bằng ẩm": "Botanical wax ester mimicking natural sebum to balance hydration",
    "cân bằng độ ẩm cho da và tóc": "Balances moisture equilibrium for hair and skin",
    "bảo vệ da khỏi tia cực tím uva / uvb": "Broad-spectrum defense against UVA/UVB ultraviolet rays",
    "tạo mùi thơm quyến rũ cho sản phẩm": "Imparts sensorial pleasant fragrance",
    "dung môi giúp kem thấm nhanh ráo mịn, kiềm dầu tức thì": "Evaporative solvent delivering fast-drying matte finish",
    "ngăn chặn vi khuẩn và nấm mốc phát triển": "Prevents microbial and mold contamination",

    # Conditions
    "da khô": "Dry skin",
    "da dầu": "Oily skin",
    "da hỗn hợp": "Combination skin",
    "da thường": "Normal skin",
    "da nhạy cảm": "Sensitive skin",
    "da mụn": "Acne-prone skin",
    "da lão hóa": "Aging skin",
    "tóc khô xơ & hư tổn": "Dry & damaged hair",
    "da đầu dầu bết": "Oily scalp",
    "da đầu gàu & ngứa": "Dandruff & itchy scalp",
    "tóc nhuộm & hóa chất": "Color-treated hair",
    "tóc xoăn & xơ rối": "Curly & frizzy hair",
    "tóc thưa rụng & yếu": "Thinning & hair loss",
    "da khô ráp & nứt nẻ": "Dry & cracked skin",
    "viêm nang lông & sần sùi (kp)": "Keratosis Pilaris (KP)",
    "da nhạy cảm & chàm ngứa": "Sensitive & eczema-prone",
    "da cơ thể bình thường": "Normal body skin",
}


def get_chatbot_response(message: str, lang: str = "vi") -> str:
    """Quy tắc tư vấn thông minh đa danh mục (Da mặt, Tóc & Da đầu, Chăm sóc cơ thể)"""
    import random
    msg = message.lower()

    if any(w in msg for w in ["xin chào", "hello", "hi", "chào", "hey"]):
        return random.choice(CHATBOT_RESPONSES_EN["greeting"] if lang == "en" else CHATBOT_RESPONSES["greeting"])
    elif any(w in msg for w in ["da khô", "khô da", "dry skin", "khô", "thiếu ẩm", "nứt nẻ"]):
        return CHATBOT_RESPONSES_EN["dry_skin"][0] if lang == "en" else CHATBOT_RESPONSES["dry_skin"][0]
    elif any(w in msg for w in ["da dầu", "dầu da", "oily", "nhờn", "bóng dầu", "đổ dầu"]):
        return CHATBOT_RESPONSES_EN["oily_skin"][0] if lang == "en" else CHATBOT_RESPONSES["oily_skin"][0]
    elif any(w in msg for w in ["mụn", "acne", "nốt đỏ", "blackhead", "whitehead", "trứng cá", "thâm mụn"]):
        return CHATBOT_RESPONSES_EN["acne"][0] if lang == "en" else CHATBOT_RESPONSES["acne"][0]
    elif any(w in msg for w in ["tóc", "hair", "gàu", "rụng tóc", "dầu gội", "dầu xả", "scalp", "da đầu", "chẻ ngọn"]):
        return CHATBOT_RESPONSES_EN["hair_care"][0] if lang == "en" else CHATBOT_RESPONSES["hair_care"][0]
    elif any(w in msg for w in ["body", "cơ thể", "dưỡng thể", "viêm nang lông", "kp", "dày sừng", "chàm", "sần sùi"]):
        return CHATBOT_RESPONSES_EN["body_care"][0] if lang == "en" else CHATBOT_RESPONSES["body_care"][0]
    elif any(w in msg for w in ["lão hóa", "nhăn", "wrinkle", "anti-aging", "collagen", "nếp nhăn", "chảy xệ"]):
        return CHATBOT_RESPONSES_EN["anti_aging"][0] if lang == "en" else CHATBOT_RESPONSES["anti_aging"][0]
    elif any(w in msg for w in ["chống nắng", "sunscreen", "spf", "uv", "tia cực tím"]):
        return CHATBOT_RESPONSES_EN["sunscreen"][0] if lang == "en" else CHATBOT_RESPONSES["sunscreen"][0]
    elif any(w in msg for w in ["nhạy cảm", "kích ứng", "sensitive", "đỏ da", "dị ứng"]):
        return CHATBOT_RESPONSES_EN["sensitive_skin"][0] if lang == "en" else CHATBOT_RESPONSES["sensitive_skin"][0]
    elif any(w in msg for w in ["routine", "bước", "quy trình", "skincare", "chăm sóc da", "thứ tự"]):
        return CHATBOT_RESPONSES_EN["routine"][0] if lang == "en" else CHATBOT_RESPONSES["routine"][0]
    else:
        # Tra cứu thành phần cụ thể
        for key in INGREDIENT_DB:
            if key in msg:
                info = INGREDIENT_DB[key]
                if lang == "en":
                    name = TRANSLATIONS_EN.get(info['vi_name'].lower(), key.title())
                    func = TRANSLATIONS_EN.get(info['function'].lower(), info['function'])
                    benefits = [TRANSLATIONS_EN.get(b.lower(), b) for b in info['benefits']]
                    caution = TRANSLATIONS_EN.get(info['caution'].lower(), info['caution']) if info.get('caution') else None
                    
                    resp = f"**{name}**\n\n"
                    resp += f"📋 Function: {func}\n"
                    resp += f"✅ Key Benefits: {', '.join(benefits)}\n"
                    if caution:
                        resp += f"⚠️ Caution: {caution}\n"
                    
                    targets_str = ", ".join(TARGET_AREAS.get(t, {}).get("en_name", t) for t in info.get("target_areas", ["face"]))
                    resp += f"🎯 Target Areas: {targets_str}"
                    return resp
                else:
                    resp = f"**{info['vi_name']}**\n\n"
                    resp += f"📋 Công dụng: {info['function']}\n"
                    resp += f"✅ Lợi ích chính: {', '.join(info['benefits'])}\n"
                    if info.get("caution"):
                        resp += f"⚠️ Lưu ý: {info['caution']}\n"
                    targets_str = ", ".join(TARGET_AREAS.get(t, {}).get("vi_name", t) for t in info.get("target_areas", ["face"]))
                    resp += f"🎯 Phân vùng áp dụng: {targets_str}"
                    return resp

        return random.choice(CHATBOT_RESPONSES_EN["default"] if lang == "en" else CHATBOT_RESPONSES["default"])


# ─────────────────────────────────────────────────────────────────────────────
# Conflict Detector cho Giỏ hàng & Routine (FR-07.1)
# ─────────────────────────────────────────────────────────────────────────────
ACTIVE_GROUPS_CONFLICT = {
    "retinol": {
        "label_vi": "Retinoids (Retinol / Retinal)",
        "label_en": "Retinoids (Retinol / Retinal)",
        "keywords": ["retinol", "retinal", "retinyl", "bakuchiol", "hydroxypinacolone retinoate", "adapalene", "tretinoin"],
    },
    "bha": {
        "label_vi": "BHA (Salicylic Acid)",
        "label_en": "BHA (Salicylic Acid)",
        "keywords": ["salicylic acid", "betaine salicylate", "capryloyl salicylic acid", "willow bark"],
    },
    "aha": {
        "label_vi": "AHA (Glycolic / Lactic / Mandelic Acid)",
        "label_en": "AHA (Glycolic / Lactic / Mandelic Acid)",
        "keywords": ["glycolic acid", "lactic acid", "mandelic acid"],
    },
    "vitamin_c": {
        "label_vi": "Vitamin C (Ascorbic Acid)",
        "label_en": "Vitamin C (Ascorbic Acid)",
        "keywords": ["ascorbic acid", "l-ascorbic acid", "3-o-ethyl ascorbic acid", "ascorbyl glucoside", "tetrahexyldecyl ascorbate"],
    },
    "benzoyl_peroxide": {
        "label_vi": "Benzoyl Peroxide",
        "label_en": "Benzoyl Peroxide",
        "keywords": ["benzoyl peroxide"],
    },
    "copper_peptides": {
        "label_vi": "Copper Peptides",
        "label_en": "Copper Peptides",
        "keywords": ["copper tripeptide-1", "copper peptide"],
    },
}

CONFLICT_RULES = [
    {
        "group_a": "retinol",
        "group_b": "bha",
        "severity": "high",
        "title_vi": "Xung đột mạnh: Retinol + BHA (Salicylic Acid)",
        "title_en": "High Conflict: Retinol + BHA (Salicylic Acid)",
        "advice_vi": "Dùng chung trong 1 buổi dễ gây kích ứng, bong tróc và suy yếu hàng rào bảo vệ da. Khuyên dùng: BHA vào buổi sáng (hoặc tối 2-4-6) và Retinol vào buổi tối (3-5-7).",
        "advice_en": "Layering in the same routine can cause severe irritation, peeling, and barrier damage. Recommendation: Use BHA in the morning (or alternate nights) and Retinol on separate nights.",
    },
    {
        "group_a": "retinol",
        "group_b": "aha",
        "severity": "high",
        "title_vi": "Xung đột mạnh: Retinol + AHA (Glycolic/Lactic Acid)",
        "title_en": "High Conflict: Retinol + AHA (Glycolic/Lactic Acid)",
        "advice_vi": "Kết hợp tẩy tế bào chết AHA nồng độ cao cùng Retinol làm tăng nguy cơ đỏ rát và nhạy cảm ánh nắng. Nên dùng luân phiên cách ngày.",
        "advice_en": "Combining AHA exfoliants with Retinol increases redness and sun sensitivity. Alternate usage on different nights.",
    },
    {
        "group_a": "retinol",
        "group_b": "benzoyl_peroxide",
        "severity": "high",
        "title_vi": "Xung đột hoạt chất: Retinol + Benzoyl Peroxide",
        "title_en": "Active Deactivation: Retinol + Benzoyl Peroxide",
        "advice_vi": "Benzoyl Peroxide có thể làm oxy hóa và vô hiệu hóa phân tử Retinol nếu thoa chồng lên nhau. Hãy dùng Benzoyl Peroxide buổi sáng và Retinol buổi tối.",
        "advice_en": "Benzoyl Peroxide can oxidize and deactivate Retinol when layered together. Apply Benzoyl Peroxide in AM and Retinol in PM.",
    },
    {
        "group_a": "retinol",
        "group_b": "vitamin_c",
        "severity": "medium",
        "title_vi": "Lưu ý kết hợp: Retinol + Vitamin C",
        "title_en": "Layering Caution: Retinol + Vitamin C",
        "advice_vi": "Hai hoạt chất mạnh hoạt động ở độ pH khác nhau. Cách phối hợp chuẩn khoa học nhất: Thoa Vitamin C vào buổi sáng (tăng hiệu quả kem chống nắng) và Retinol vào buổi tối.",
        "advice_en": "Both potent actives work best at different pH levels. Best practice: Apply Vitamin C in the morning (under sunscreen) and Retinol at night.",
    },
    {
        "group_a": "aha",
        "group_b": "vitamin_c",
        "severity": "medium",
        "title_vi": "Lưu ý độ pH: AHA + Vitamin C",
        "title_en": "Acid Overload Caution: AHA + Vitamin C",
        "advice_vi": "Chồng nhiều lớp axit pH thấp cùng lúc dễ gây châm chích cho da nhạy cảm. Khuyên dùng Vitamin C buổi sáng và AHA buổi tối.",
        "advice_en": "Layering multiple low-pH acids may cause stinging on sensitive skin. Separate into AM (Vitamin C) and PM (AHA).",
    },
    {
        "group_a": "bha",
        "group_b": "vitamin_c",
        "severity": "medium",
        "title_vi": "Lưu ý độ pH: BHA + Vitamin C",
        "title_en": "Acid Overload Caution: BHA + Vitamin C",
        "advice_vi": "Dùng BHA và Vitamin C liên tiếp có thể gây khô căng da. Nên dùng Vitamin C vào buổi sáng và BHA vào buổi tối.",
        "advice_en": "Using BHA and Vitamin C back-to-back may cause dryness. Use Vitamin C in the morning and BHA in the evening.",
    },
    {
        "group_a": "aha",
        "group_b": "bha",
        "severity": "medium",
        "title_vi": "Lưu ý quá tải tẩy da chết: AHA + BHA từ 2 sản phẩm",
        "title_en": "Over-Exfoliation Caution: Separate AHA + BHA Products",
        "advice_vi": "Sử dụng đồng thời 2 sản phẩm AHA và BHA riêng biệt dễ dẫn đến quá tải tẩy tế bào chết (over-exfoliation). Chỉ nên dùng tối đa 2-3 lần/tuần và dưỡng ẩm phục hồi kỹ.",
        "advice_en": "Using two separate AHA and BHA products simultaneously may cause over-exfoliation. Limit to 2-3 times per week and replenish with barrier moisturizer.",
    },
    {
        "group_a": "copper_peptides",
        "group_b": "vitamin_c",
        "severity": "medium",
        "title_vi": "Xung đột hoạt chất: Copper Peptides + Vitamin C",
        "title_en": "Active Conflict: Copper Peptides + Vitamin C",
        "advice_vi": "Ion đồng trong Copper Peptides có thể oxy hóa Vitamin C (Ascorbic Acid) làm giảm hiệu quả của cả hai. Nên dùng cách buổi Sáng / Tối.",
        "advice_en": "Copper ions can oxidize Ascorbic Acid, reducing efficacy of both actives. Alternate between AM and PM routines.",
    },
]


def detect_product_conflicts(products: List[Dict], lang: str = "vi") -> Dict:
    """
    Quét danh sách sản phẩm trong Giỏ hàng hoặc Routine để phát hiện xung đột hoạt chất (FR-07.1).
    """
    product_actives: List[Dict] = []

    for prod in products:
        pid = str(prod.get("product_id", ""))
        pname = prod.get("product_name", "")
        bname = prod.get("brand_name", "")
        text_blob = f"{pname} {prod.get('highlights', '')} {prod.get('ingredients', '')}".lower()

        detected_groups = {}
        for gkey, ginfo in ACTIVE_GROUPS_CONFLICT.items():
            matched_kw = [kw for kw in ginfo["keywords"] if kw in text_blob]
            if matched_kw:
                detected_groups[gkey] = matched_kw[0]

        if detected_groups:
            product_actives.append({
                "product_id": pid,
                "product_name": pname,
                "brand_name": bname,
                "actives": [
                    {
                        "group": gk,
                        "label": ACTIVE_GROUPS_CONFLICT[gk]["label_en" if lang == "en" else "label_vi"],
                        "matched_ingredient": m_ing,
                    }
                    for gk, m_ing in detected_groups.items()
                ],
                "groups": set(detected_groups.keys()),
            })

    conflicts = []
    seen_pairs = set()

    for i in range(len(product_actives)):
        for j in range(i + 1, len(product_actives)):
            pa = product_actives[i]
            pb = product_actives[j]
            if pa["product_id"] == pb["product_id"]:
                continue

            for rule in CONFLICT_RULES:
                ga, gb = rule["group_a"], rule["group_b"]
                has_match = (ga in pa["groups"] and gb in pb["groups"]) or (gb in pa["groups"] and ga in pb["groups"])
                if has_match:
                    pair_key = tuple(sorted([pa["product_id"], pb["product_id"]]) + [ga, gb])
                    if pair_key not in seen_pairs:
                        seen_pairs.add(pair_key)
                        prod_1 = pa if ga in pa["groups"] else pb
                        prod_2 = pb if prod_1 is pa else pa
                        conflicts.append({
                            "severity": rule["severity"],
                            "title": rule["title_en" if lang == "en" else "title_vi"],
                            "advice": rule["advice_en" if lang == "en" else "advice_vi"],
                            "group_a": ACTIVE_GROUPS_CONFLICT[ga]["label_en" if lang == "en" else "label_vi"],
                            "group_b": ACTIVE_GROUPS_CONFLICT[gb]["label_en" if lang == "en" else "label_vi"],
                            "product_a": {
                                "product_id": prod_1["product_id"],
                                "product_name": prod_1["product_name"],
                                "brand_name": prod_1["brand_name"],
                            },
                            "product_b": {
                                "product_id": prod_2["product_id"],
                                "product_name": prod_2["product_name"],
                                "brand_name": prod_2["brand_name"],
                            },
                        })

    # Clean non-serializable sets
    clean_actives = [
        {k: v for k, v in item.items() if k != "groups"}
        for item in product_actives
    ]

    return {
        "has_conflicts": len(conflicts) > 0,
        "conflict_count": len(conflicts),
        "conflicts": conflicts,
        "product_actives": clean_actives,
    }

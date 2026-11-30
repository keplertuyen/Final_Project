import os
import glob
import ast
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_RAW_DIR = os.path.join(BASE_DIR, "..", "sephora_data")
DATA_CLEAN_EXTERNAL_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "data", "cleaned"))

os.makedirs(DATA_CLEAN_EXTERNAL_DIR, exist_ok=True)

# ══════════════════════════════════════════════════════════════════════════════
# 1. CLEANING PRODUCTS
# ══════════════════════════════════════════════════════════════════════════════
def clean_products():
    print(" Bắt đầu làm sạch PRODUCTS...")
    prod_raw_path = os.path.join(DATA_RAW_DIR, "product_info.csv")
    if not os.path.exists(prod_raw_path):
        raise FileNotFoundError(f"Không tìm thấy file: {prod_raw_path}")
        
    df_prod = pd.read_csv(prod_raw_path, low_memory=False)
    print(f"  Dữ liệu thô: {df_prod.shape[0]} dòng, {df_prod.shape[1]} cột")

    # B1: Xóa trùng lặp theo product_id
    n_dup = df_prod.duplicated(subset='product_id').sum()
    df_prod = df_prod.drop_duplicates(subset='product_id', keep='first')
    print(f"  B1: Đã xóa {n_dup} sản phẩm trùng lặp.")

    # B2: Gán giá trị mặc định cho reviews, rating và tính rating (Bayesian Average)
    df_prod['reviews'] = df_prod['reviews'].fillna(0).astype(int)
    
    # Tính rating trung bình toàn sàn làm trọng số giả lập
    global_mean = df_prod['rating'].mean()
    if pd.isna(global_mean):
        global_mean = 4.2
    
    df_prod['rating'] = df_prod['rating'].fillna(global_mean)
    
    # Bayesian Average: co rating về trung bình (ngưỡng tin cậy 10 review)
    min_reviews = 10
    df_prod['rating'] = df_prod.apply(
        lambda r: global_mean if r['reviews'] == 0
        else (r['reviews'] * r['rating'] + min_reviews * global_mean) / (r['reviews'] + min_reviews),
        axis=1
    )
    print(f"  B2: Điền khuyết rating, reviews & áp dụng Bayesian Average thành công (global mean: {global_mean:.2f}).")

    # B3: Điền khuyết highlights (quét từ khóa tìm loại da)
    SKIN_TYPE_KEYWORDS = {
        'oily':        ['oil-free', 'mattifying', 'purifying', 'balancing'],
        'dry':         ['hydrating', 'moisturizing', 'nourishing', 'rich cream'],
        'sensitive':   ['gentle', 'fragrance-free', 'hypoallergenic', 'calming'],
        'combination': ['balancing', 'pore-minimizing'],
    }
    
    # Gán nhãn mặc định an toàn theo primary_category
    PRIMARY_CATEGORY_DEFAULTS = {
        'Skincare': "['Best for Normal Skin']",
        'Makeup': "['Best for Normal Skin']",
        'Fragrance': "['Layerable Scent']",
        'Hair': "['Healthy Hair']"
    }

    def infer_highlights(row):
        raw_hl = row['highlights']
        # Nếu đã có sẵn và không phải null
        if pd.notnull(raw_hl) and str(raw_hl).strip() != "" and str(raw_hl) != "[]":
            return raw_hl
        
        # Quét tên và thành phần tìm loại da
        inferred = []
        name_ing_text = (str(row['product_name']) + " " + str(row['ingredients'])).lower()
        for skin, keywords in SKIN_TYPE_KEYWORDS.items():
            if any(kw in name_ing_text for kw in keywords):
                inferred.append(f"Best for {skin.title()} Skin")
        
        # Nếu có từ khóa khớp
        if inferred:
            return str(inferred)
        
        # Nếu không có từ khóa, dùng nhãn mặc định theo danh mục chính
        cat = row['primary_category']
        return PRIMARY_CATEGORY_DEFAULTS.get(cat, "[]")

    df_prod['highlights'] = df_prod.apply(infer_highlights, axis=1)
    print("  B3: Đã khôi phục các giá trị highlights bị null dựa theo tên, ingredients và category.")

    # B4: Điền khuyết danh mục cấp 3 (tertiary_category)
    SECONDARY_TO_TERTIARY = {
        'Moisturizers':   'Face Moisturizers',
        'Cleansers':      'Face Wash & Cleansers',
        'Serums':         'Face Serums',
        'Toners':         'Toners',
        'Eye Care':       'Eye Cream & Treatments',
        'Sunscreen':      'Face Sunscreen',
        'Lip Care':       'Lip Treatments & Masks',
    }

    def infer_tertiary_category(row):
        t_cat = row['tertiary_category']
        if pd.notnull(t_cat) and str(t_cat).strip() != "" and str(t_cat) != "Other":
            return t_cat
        
        # 1. Thử map từ secondary_category
        s_cat = row['secondary_category']
        if pd.notnull(s_cat) and s_cat in SECONDARY_TO_TERTIARY:
            return SECONDARY_TO_TERTIARY[s_cat]
        
        # 2. Quy tắc regex quét tên sản phẩm (đặc biệt cho Mini Size và Gifts)
        name = str(row['product_name']).lower()
        if s_cat == 'Skincare' or row['primary_category'] == 'Skincare':
            if any(w in name for w in ['cream', 'moisturizer', 'lotion', 'gel']): return 'Face Moisturizers'
            if any(w in name for w in ['wash', 'cleanser', 'cleansing']): return 'Face Wash & Cleansers'
            if any(w in name for w in ['serum', 'concentrate']): return 'Face Serums'
            if 'oil' in name: return 'Face Oils'
            if 'toner' in name: return 'Toners'
            if 'eye' in name: return 'Eye Cream & Treatments'
            if 'mask' in name: return 'Face Masks'
            if 'sunscreen' in name: return 'Face Sunscreen'
            return 'Face Moisturizers'
            
        elif s_cat == 'Makeup' or row['primary_category'] == 'Makeup':
            if 'mascara' in name: return 'Mascara'
            if any(w in name for w in ['lipstick', 'lip', 'gloss', 'balm']): return 'Lipstick'
            if any(w in name for w in ['eyebrow', 'brow']): return 'Eyebrow'
            if 'eyeliner' in name: return 'Eyeliner'
            if 'blush' in name: return 'Blush'
            if 'primer' in name: return 'Face Primer'
            if 'foundation' in name: return 'Foundation'
            if any(w in name for w in ['powder', 'setting']): return 'Setting Spray & Powder'
            if 'highlighter' in name: return 'Highlighter'
            if 'bronzer' in name: return 'Bronzer'
            return 'Foundation'
            
        elif s_cat == 'Hair' or row['primary_category'] == 'Hair':
            if 'shampoo' in name: return 'Shampoo'
            if 'conditioner' in name: return 'Conditioner'
            if any(w in name for w in ['oil', 'serum', 'treatment']): return 'Hair Styling Products'
            return 'Hair Styling Products'
            
        elif s_cat == 'Fragrance' or row['primary_category'] == 'Fragrance':
            return 'Rollerballs & Travel Size'
            
        return 'Other'

    df_prod['tertiary_category'] = df_prod.apply(infer_tertiary_category, axis=1)
    df_prod['secondary_category'] = df_prod['secondary_category'].fillna('Other')
    print("  B4: Đã khôi phục các giá trị tertiary_category bị null thành công.")

    # B5: Điền khuyết ingredients
    df_prod['ingredients'] = df_prod['ingredients'].fillna('No ingredient data available')
    df_prod['has_ingredients'] = df_prod['ingredients'].apply(
        lambda x: 0 if x == 'No ingredient data available' or pd.isna(x) else 1
    )
    print("  B5: Điền khuyết ingredients & tạo cột bool has_ingredients thành công.")

    # B6: Các cột UI khác (size, variation_type, variation_value, is_on_sale)
    df_prod['size'] = df_prod['size'].fillna('N/A')
    df_prod['variation_type'] = df_prod['variation_type'].fillna('Single')
    df_prod['variation_value'] = df_prod['variation_value'].fillna('Standard')
    df_prod['is_on_sale'] = df_prod['sale_price_usd'].notna().astype(int)
    
    # Loại bỏ giá <= 0
    df_prod = df_prod[df_prod['price_usd'] > 0]
    
    # Chỉnh chuẩn chuỗi
    for col in ['brand_name', 'product_name', 'primary_category', 'secondary_category', 'tertiary_category']:
        df_prod[col] = df_prod[col].astype(str).str.strip()
        
    # Thêm price_range & rating_tier
    df_prod['price_range'] = pd.cut(
        df_prod['price_usd'],
        bins=[0, 20, 50, 100, float('inf')],
        labels=['Budget (<$20)', 'Mid ($20-50)', 'Premium ($50-100)', 'Luxury (>$100)']
    )
    df_prod['rating_tier'] = pd.cut(
        df_prod['rating'],
        bins=[0, 3.0, 4.0, 4.5, 5.01],
        labels=['Low (<3)', 'Average (3-4)', 'Good (4-4.5)', 'Excellent (>4.5)']
    )

    # Làm sạch các cột ingredients và highlights trực tiếp (In-place) cho model AI và lưu trữ
    def parse_ingredients(raw):
        if raw == 'No ingredient data available' or pd.isna(raw):
            return ''
        try:
            lst = ast.literal_eval(raw)
            combined = ', '.join(lst) if isinstance(lst, list) else str(raw)
        except:
            combined = str(raw)
        items = [i.strip().lower() for i in combined.split(',') if len(i.strip()) > 2]
        return ', '.join(items)

    def parse_highlights(raw):
        try:
            lst = ast.literal_eval(raw)
            return ', '.join(lst) if isinstance(lst, list) else ''
        except:
            # Nếu là chuỗi thường chứa dấu phẩy
            if isinstance(raw, str):
                return raw.replace('[', '').replace(']', '').replace("'", "").strip()
            return ''

    df_prod['ingredients'] = df_prod['ingredients'].apply(parse_ingredients)
    df_prod['highlights']  = df_prod['highlights'].apply(parse_highlights)

    print(f"Hoàn tất PRODUCTS! Kích thước sau làm sạch: {df_prod.shape}")
    return df_prod


# ══════════════════════════════════════════════════════════════════════════════
# 2. CLEANING REVIEWS
# ══════════════════════════════════════════════════════════════════════════════
def clean_reviews(valid_pids):
    print(" Bắt đầu làm sạch REVIEWS...")
    review_files = sorted(glob.glob(os.path.join(DATA_RAW_DIR, "reviews_*.csv")))
    if not review_files:
        raise FileNotFoundError(f"Không tìm thấy file reviews_*.csv trong {DATA_RAW_DIR}")
        
    dfs = []
    for f in review_files:
        print(f"  Đang đọc {os.path.basename(f)}...")
        tmp = pd.read_csv(f, low_memory=False)
        dfs.append(tmp)
        
    df_rev = pd.concat(dfs, ignore_index=True)
    if 'Unnamed: 0' in df_rev.columns:
        df_rev = df_rev.drop(columns=['Unnamed: 0'])
        
    print(f"  Tổng số lượng review thô: {df_rev.shape[0]} dòng")

    # B1: Xóa trùng lặp
    n_dup = df_rev.duplicated().sum()
    df_rev = df_rev.drop_duplicates()
    print(f"  B1: Đã xóa {n_dup} review trùng lặp.")

    # B2: Lọc rating hợp lệ [1, 5]
    n_inv = (~df_rev['rating'].between(1, 5)).sum()
    df_rev = df_rev[df_rev['rating'].between(1, 5)]
    print(f"  B2: Đã loại {n_inv} review có rating lỗi.")

    # B3: Chỉ giữ lại review của sản phẩm hợp lệ
    n_before = len(df_rev)
    df_rev = df_rev[df_rev['product_id'].isin(valid_pids)]
    print(f"  B3: Loại {n_before - len(df_rev)} review không khớp product_id.")

    # B4: Điền khuyết các cột thông tin
    df_rev['review_text'] = df_rev['review_text'].fillna('')
    
    # Điền khuyết review_title: lấy 10 từ đầu của review_text
    def infer_title(row):
        title = row['review_title']
        if pd.notnull(title) and str(title).strip() != "":
            return title
        words = str(row['review_text']).split()
        if words:
            return ' '.join(words[:10]) + "..."
        return "No Title"

    df_rev['review_title'] = df_rev.apply(infer_title, axis=1)

    # Điền khuyết các cột thông tin phụ thành 'unknown'
    for col in ['skin_type', 'skin_tone', 'hair_color', 'eye_color']:
        df_rev[col] = df_rev[col].fillna('unknown')

    # B5: Điền khuyết is_recommended
    def infer_is_recommended(row):
        rec = row['is_recommended']
        if pd.notnull(rec):
            return rec
        rating = row['rating']
        if rating >= 4:
            return 1.0
        elif rating <= 2:
            return 0.0
        return np.nan # Giữ nguyên null cho rating = 3

    df_rev['is_recommended'] = df_rev.apply(infer_is_recommended, axis=1)

    # B6: Điền khuyết & làm tròn helpfulness
    df_rev['total_feedback_count'] = df_rev['total_feedback_count'].fillna(0).astype(int)
    df_rev['total_pos_feedback_count'] = df_rev['total_pos_feedback_count'].fillna(0).astype(int)
    df_rev['helpfulness'] = df_rev.apply(
        lambda r: round(r['total_pos_feedback_count'] / r['total_feedback_count'], 4)
        if r['total_feedback_count'] > 0 else np.nan,
        axis=1
    )

    print(f"Hoàn tất REVIEWS! Kích thước sau làm sạch: {df_rev.shape}")
    return df_rev


# ══════════════════════════════════════════════════════════════════════════════
# MAIN RUNNER
# ══════════════════════════════════════════════════════════════════════════════
def main():
    print("="*60)
    print("     BẮT ĐẦU CHẠY LOGIC LÀM SẠCH DỮ LIỆU SEPHORA")
    print("="*60)
    
    # 1. Clean Products
    df_prod = clean_products()
    
    # 2. Clean Reviews
    valid_pids = set(df_prod['product_id'])
    df_rev = clean_reviews(valid_pids)
    
    # 3. Save to files
    print("\nĐang xuất các file CSV sạch ra thư mục...")
    
    prod_out = os.path.join(DATA_CLEAN_EXTERNAL_DIR, "products_cleaned.csv")
    rev_out = os.path.join(DATA_CLEAN_EXTERNAL_DIR, "reviews_cleaned.csv")
    df_prod.to_csv(prod_out, index=False)
    df_rev.to_csv(rev_out, index=False)
    print(f"  -> Đã lưu {prod_out}")
    print(f"  -> Đã lưu {rev_out}")
    
    print("\nHOÀN THÀNH LÀM SẠCH DỮ LIỆU THÀNH CÔNG!")
    print("="*60)

if __name__ == "__main__":
    main()

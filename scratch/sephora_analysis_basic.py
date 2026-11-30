import pandas as pd
import numpy as np
import json
import glob

# Cấu hình hiển thị để Pandas không ẩn bớt cột (tránh dấu ba chấm ...)
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)

print("=== BẮT ĐẦU PHÂN TÍCH DỮ LIỆU SEPHORA (PRODUCTION WORKFLOW) ===\n")

# ==============================================================================
# MỤC 0: LOAD DỮ LIỆU & GỘP FILE REVIEWS
# ==============================================================================
print("--- Mục 0: Load Dữ Liệu & Gộp Toàn Bộ File Reviews ---")

# 1. Đọc file thông tin sản phẩm
df_prod = pd.read_csv("sephora_data/product_info.csv")

# 2. Tìm tất cả các file reviews có trong thư mục sephora_data
cac_file_reviews = sorted(glob.glob('sephora_data/reviews_*.csv'))
print("Các file reviews tìm thấy để gộp:")
for f in cac_file_reviews:
    print(f" - {f}")

# 3. Đọc và gộp tất cả các file reviews thành một bảng duy nhất
list_df_reviews = []
for f in cac_file_reviews:
    df_tam = pd.read_csv(f, low_memory=False)
    list_df_reviews.append(df_tam)

# Gộp (nối) tất cả DataFrames theo dòng bằng hàm concat
df_rev = pd.concat(list_df_reviews, ignore_index=True)

print(f"\n=> Bảng sản phẩm (product_info) có: {df_prod.shape[0]} dòng và {df_prod.shape[1]} cột.")
print(f"=> Bảng đánh giá sau khi gộp (reviews) có: {df_rev.shape[0]} dòng và {df_rev.shape[1]} cột.")
print("\n" + "="*50 + "\n")


# ==============================================================================
# MỤC 1: MISSING VALUES / NULL TRONG BẢNG SẢN PHẨM
print("Mục 1: Kiểm Tra Dữ Liệu Bị Thiếu (Null) Trong Bảng Sản Phẩm")
so_luong_null = df_prod.isnull().sum()
tong_so_dong = len(df_prod)
phan_tram_null = (so_luong_null / tong_so_dong * 100).round(2)
bang_thong_ke_null = pd.DataFrame({
    'So_Luong_Null': so_luong_null,
    'Phan_Tram_Null': phan_tram_null
})
bang_thieu = bang_thong_ke_null[bang_thong_ke_null['So_Luong_Null'] > 0]
bang_thieu_sap_xep = bang_thieu.sort_values(by='Phan_Tram_Null', ascending=False)
print("Các cột có dữ liệu bị thiếu (sắp xếp giảm dần):")
print(bang_thieu_sap_xep)
print("\n" + "="*50 + "\n")


# ==============================================================================
# MỤC 2: KIỂM TRA DỮ LIỆU BỊ DUPLICATES TRONG BẢNG SẢN PHẨM
print("Mục 2: Kiểm Tra Dữ Liệu Bị Trùng Lặp (Duplicates) Trong Bảng Sản Phẩm")
so_trung_id = df_prod['product_id'].duplicated().sum()
print(f"Số lượng product_id bị trùng: {so_trung_id} (Kết quả bằng 0 nghĩa là các ID là duy nhất).")

mat_na_trung_ten_brand = df_prod.duplicated(subset=['product_name', 'brand_name'], keep=False)
cac_dong_trung_ten_brand = df_prod[mat_na_trung_ten_brand]
print(f"Số dòng liên quan đến trùng Tên + Brand: {len(cac_dong_trung_ten_brand)}")

mat_na_trung_tuyet_doi = df_prod.duplicated(
    subset=['product_name', 'brand_name', 'size', 'price_usd'], 
    keep=False
)
cac_dong_trung_tuyet_doi = df_prod[mat_na_trung_tuyet_doi]
print(f"Số dòng trùng hoàn toàn nội dung (nhưng khác ID): {len(cac_dong_trung_tuyet_doi)}")

print("\nVí dụ các sản phẩm trùng lặp nội dung thực tế:")
cac_dong_trung_rut_gon = cac_dong_trung_tuyet_doi[['product_id', 'product_name', 'brand_name', 'size', 'price_usd', 'value_price_usd']]
print(cac_dong_trung_rut_gon.sort_values(by=['brand_name', 'product_name']).head(32))
print("\n" + "="*50 + "\n")


# ==============================================================================
# MỤC 3: KIỂM TRA LOGIC CỦA GIÁ TRỊ (Value Range & Logic Checks) TRONG BẢNG SẢN PHẨM
print("Mục 3: Kiểm Tra Logic Của Giá Trị Trong Bảng Sản Phẩm")
rating_nho_nhat = df_prod['rating'].min()
rating_lon_nhat = df_prod['rating'].max()
print(f"Rating nhỏ nhất trong dữ liệu: {rating_nho_nhat}")
print(f"Rating lớn nhất trong dữ liệu: {rating_lon_nhat}")

rating_sai = df_prod[(df_prod['rating'] < 1) | (df_prod['rating'] > 5)]
print(f"Số dòng có rating ngoài khoảng [1, 5]: {len(rating_sai)}")

co_ca_hai_gia = df_prod[df_prod['value_price_usd'].notna() & df_prod['price_usd'].notna()]
vi_pham_gia = co_ca_hai_gia[co_ca_hai_gia['value_price_usd'] < co_ca_hai_gia['price_usd']]
print(f"Số lượng sản phẩm có trị giá gốc (value_price) nhỏ hơn giá bán (price): {len(vi_pham_gia)}")

print("\nCác sản phẩm bị sai logic giá bán:")
print(vi_pham_gia[['product_id', 'product_name', 'brand_name', 'price_usd', 'value_price_usd']])
print("\n" + "="*50 + "\n")


# ==============================================================================
# MỤC 4: SỰ NHẤT QUÁN GIỮA CÁC CỘT LIÊN QUAN (Cross-Column Consistency) TRONG BẢNG SẢN PHẨM
print("Mục 4: Sự Nhất Quán Giữa Các Cột Liên Quan Trong Bảng Sản Phẩm")
bien_the_loi = df_prod[df_prod['variation_type'].notna() & df_prod['variation_value'].isna()]
print(f"Số dòng có phân loại (variation_type) nhưng bị trống giá trị phân loại (variation_value): {len(bien_the_loi)}")
print("\nMột số dòng bị lỗi biến thể:")
print(bien_the_loi[['product_id', 'product_name', 'variation_type', 'variation_value']].head(4))

co_tertiary_nhung_khong_secondary = df_prod[df_prod['tertiary_category'].notna() & df_prod['secondary_category'].isna()]
co_secondary_nhung_khong_primary = df_prod[df_prod['secondary_category'].notna() & df_prod['primary_category'].isna()]
print(f"\nSố dòng có danh mục tertiary nhưng thiếu danh mục secondary: {len(co_tertiary_nhung_khong_secondary)}")
print(f"Số dòng có danh mục secondary nhưng thiếu danh mục primary: {len(co_secondary_nhung_khong_primary)}")

khuyet_danh_muc_trung_cap = df_prod[df_prod['secondary_category'].isna()]
print("\nCác sản phẩm bị khuyết danh mục trung cấp (secondary_category):")
print(khuyet_danh_muc_trung_cap[['product_id', 'product_name', 'primary_category', 'secondary_category']])
print("\n" + "="*50 + "\n")


# ==============================================================================
# MỤC 5: SẢN PHẨM KHÔNG CÓ ENGAGEMENT
print("Mục 5: Các sản phẩm 0 lượt thích, không có điểm rating và không có review nào")
df_cold_start = df_prod[
    (df_prod['loves_count'] == 0) & 
    df_prod['rating'].isna() & 
    df_prod['reviews'].isna()
]
print(f"Số lượng sản phẩm 0 lượt thích, không có điểm rating và không có review nào trong hệ thống: {len(df_cold_start)}")
print("\n" + "="*50 + "\n")


# ==============================================================================
# MỤC 6: KIỂM TRA GIÁ TRỊ THIẾU (MISSING VALUES) TRONG BẢNG REVIEWS GỘP
print("Mục 6: Kiểm Tra Giá Trị Thiếu (Missing Values) Trong Bảng Reviews Gộp")
so_null_rev = df_rev.isnull().sum()
phan_tram_null_rev = (so_null_rev / len(df_rev) * 100).round(2)
bang_null_rev = pd.DataFrame({'So_Luong_Null': so_null_rev, 'Phan_Tram_Null': phan_tram_null_rev})
print("Thống kê các cột bị thiếu trong reviews gộp:")
print(bang_null_rev[bang_null_rev['So_Luong_Null'] > 0].sort_values(by='Phan_Tram_Null', ascending=False))
print("\n" + "="*50 + "\n")


# ==============================================================================
# MỤC 7: KIỂM TRA ĐỊNH DẠNG MÃ KHÁCH HÀNG (author_id) TRONG BẢNG REVIEWS GỘP
print("Mục 7: Kiểm Tra Định Dạng Mã Khách Hàng (author_id) Trong Bảng Reviews Gộp")
cac_author_khong_phai_so = df_rev[~df_rev['author_id'].astype(str).str.match(r'^\d+$')]
list_author_loi = cac_author_khong_phai_so['author_id'].unique().tolist()
print(f"Đoạn code tìm ra {len(cac_author_khong_phai_so)} dòng có mã người dùng bị dị thường (chứa ký tự chữ):")
print(list_author_loi)
print("\n" + "="*50 + "\n")


# ==============================================================================
# MỤC 8: KIỂM TRA NHÃN PHÂN LOẠI KHÔNG NHẤT QUÁN TRONG CỘT MÀU MẮT
print("Mục 8: Kiểm Tra Nhãn Phân Loại Không Nhất Quán Trong Cột Màu Mắt")
print("Tần suất đếm được của cột màu mắt (eye_color):")
print(df_rev['eye_color'].value_counts())
print("\n" + "="*50 + "\n")


# ==============================================================================
# MỤC 9: KIỂM TRA TRÙNG LẶP ĐÁNH GIÁ (DUPLICATE REVIEWS) TRONG BẢNG REVIEWS GỘP
print("Mục 9: Kiểm Tra Trùng Lặp Đánh Giá (Duplicate Reviews) Trong Bảng Reviews Gộp")
mat_na_trung_danh_gia = df_rev.duplicated(subset=['author_id', 'product_id'], keep=False)
cac_dong_trung_danh_gia = df_rev[mat_na_trung_danh_gia]
print(f"Số dòng đánh giá trùng lặp cặp (cùng author review cùng sản phẩm): {len(cac_dong_trung_danh_gia)} dòng.")
print("Ví dụ về một số đánh giá trùng lặp:")
print(cac_dong_trung_danh_gia[['author_id', 'product_id', 'rating', 'submission_time']].sort_values(by=['author_id', 'product_id']).head(6))
print("\n" + "="*50 + "\n")


# ==============================================================================
# MỤC 10: KIỂM TRA MÂU THUẪN LOGIC CHÉO GIỮA ĐIỂM SỐ & KHUYÊN DÙNG TRONG BẢNG REVIEWS GỘP
print("Mục 10: Kiểm Tra Mâu Thuẫn Logic Chéo Giữa Điểm Số & Khuyên Dùng Trong Bảng Reviews Gộp")
rate1_khuyen_dung = df_rev[(df_rev['rating'] == 1.0) & (df_rev['is_recommended'] == 1.0)]
rate5_khong_khuyen_dung = df_rev[(df_rev['rating'] == 5.0) & (df_rev['is_recommended'] == 0.0)]
print(f" - Số lượng review đánh giá 1 sao nhưng vẫn khuyên dùng (is_recommended = 1): {len(rate1_khuyen_dung)} dòng.")
print(f" - Số lượng review đánh giá 5 sao nhưng KHÔNG khuyên dùng (is_recommended = 0): {len(rate5_khong_khuyen_dung)} dòng.")
print("\n" + "="*50)
print("=== KẾT THÚC QUÁ TRÌNH PHÂN TÍCH DỮ LIỆU SEPHORA (PRODUCTION) ===")
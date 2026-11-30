import pandas as pd
import glob
import os

sephora_dir = "../sephora_data"
review_files = sorted(glob.glob(os.path.join(sephora_dir, "reviews_*.csv")))
product_file = os.path.join(sephora_dir, "product_info.csv")

print("==================================================")
print("BÁO CÁO KHẢO SÁT CHI TIẾT CÁC FILE CSV")
print("==================================================\n")

# 1. Product Info
if os.path.exists(product_file):
    df_prod = pd.read_csv(product_file, nrows=5)
    print(f"File thông tin sản phẩm: {os.path.basename(product_file)}")
    print(f"   - Số lượng cột: {len(df_prod.columns)}")
    print(f"   - Danh sách cột: {list(df_prod.columns)}")
    print(f"   - Khóa định danh chính (Foreign Key): 'product_id'\n")

# 2. Khảo sát từng file Review
reviews_metadata = {}

print("Chi tiết từng file Review:")
for f in review_files:
    basename = os.path.basename(f)
    # Read columns and basic stats
    df = pd.read_csv(f, low_memory=False)
    pids = set(df['product_id'].dropna().astype(str).unique())
    authors = set(df['author_id'].dropna().astype(str).unique())
    
    reviews_metadata[basename] = {
        'total_rows': len(df),
        'unique_products': len(pids),
        'unique_authors': len(authors),
        'avg_rating': df['rating'].mean(),
        'missing_text': df['review_text'].isna().sum(),
        'pids': pids,
        'authors': authors
    }
    
    print(f"   File: {basename}")
    print(f"      - Số lượng review: {len(df):,}")
    print(f"      - Số sản phẩm được đánh giá: {len(pids):,}")
    print(f"      - Số người dùng đánh giá (authors): {len(authors):,}")
    print(f"      - Điểm đánh giá trung bình (rating): {df['rating'].mean():.2f}/5")
    print(f"      - Số dòng bị thiếu review_text: {df['review_text'].isna().sum():,}")
    print(f"      - Tỉ lệ khuyến nghị mua (recommended): {df['is_recommended'].mean()*100:.1f}%\n")

# 3. Phân tích mối quan hệ giữa các file Review
print("==================================================")
print("PHÂN TÍCH MỐI QUAN HỆ GIỮA CÁC FILE REVIEW")
print("==================================================\n")

# Kiểm tra trùng lặp Product ID
print("1. Kiểm tra sự trùng lặp Product IDs giữa các file (Phân mảnh dữ liệu):")
keys = list(reviews_metadata.keys())
overlap_products = False
for i in range(len(keys)):
    for j in range(i + 1, len(keys)):
        f1, f2 = keys[i], keys[j]
        intersection = reviews_metadata[f1]['pids'].intersection(reviews_metadata[f2]['pids'])
        if len(intersection) > 0:
            overlap_products = True
            print(f"   Phát hiện trùng lặp sản phẩm giữa {f1} và {f2}: {len(intersection)} sản phẩm trùng!")
        else:
            print(f"   {f1} và {f2} không trùng sản phẩm (0 sản phẩm chung).")

if not overlap_products:
    print("\n   Kết luận 1: Các file review được chia tách theo phương pháp 'Phân mảnh ngang' (Horizontal Partitioning) tuyệt đối dựa trên danh sách sản phẩm. Mỗi file chứa toàn bộ các đánh giá của một nhóm sản phẩm độc lập.\n")

# Kiểm tra sự trùng lặp Author ID (Người dùng viết review chéo)
print("2. Kiểm tra sự giao thoa người dùng (Author IDs) giữa các file:")
all_authors_sets = [reviews_metadata[f]['authors'] for f in keys]
union_authors = set().union(*all_authors_sets)
total_unique_authors = len(union_authors)
sum_authors = sum(len(s) for s in all_authors_sets)

overlap_count = sum_authors - total_unique_authors
print(f"   - Tổng số Author ID độc lập trên toàn bộ hệ thống: {total_unique_authors:,}")
print(f"   - Tổng số Author ID cộng dồn từ các file riêng lẻ: {sum_authors:,}")
print(f"   - Số lượng Author ID trùng lặp (viết đánh giá chéo giữa nhiều file): {overlap_count:,} ({overlap_count/total_unique_authors*100:.2f}%)")

# Liệt kê chéo giữa các cặp file
print("\n   Chi tiết người dùng viết đánh giá chung giữa các file:")
for i in range(len(keys)):
    for j in range(i + 1, len(keys)):
        f1, f2 = keys[i], keys[j]
        intersection = reviews_metadata[f1]['authors'].intersection(reviews_metadata[f2]['authors'])
        print(f"      - Giữa {f1} và {f2}: {len(intersection):,} người dùng chung.")

print("\n   Kết luận 2: Mặc dù sản phẩm được chia tách độc lập vào từng file, người dùng (users) lại hoạt động giao thoa chéo. Một khách hàng có thể mua và viết nhận xét cho các sản phẩm nằm ở các file khác nhau.")
print("   Ý nghĩa thực tế: Để xây dựng mô hình Gợi ý cộng tác (Collaborative Filtering - SVD), bắt buộc phải gộp (concatenate) toàn bộ 5 file này lại thành một tập dữ liệu lớn. Nếu huấn luyện riêng lẻ từng file, mô hình sẽ bị thiếu hụt dữ liệu hành vi mua sắm chéo của khách hàng, làm giảm độ chính xác gợi ý đáng kể.\n")

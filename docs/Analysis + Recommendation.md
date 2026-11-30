# 1. EDA
### 1.1 product_info.csv
Mỗi sản phẩm có 27 cột:

| Tên cột            | Kiểu dữ liệu | Số dòng null | Tỉ lệ null | Mô tả + chú thích nghiệp vụ                                       |
| ------------------ | ------------ | ------------ | ---------- | ----------------------------------------------------------------- |
| product_id         | str          | 0            | 0.0%       | Mã định danh duy nhất của sản phẩm (Ví dụ: P473671)               |
| product_name       | str          | 0            | 0.0%       | Tên thương mại đầy đủ của sản phẩm                                |
| brand_id           | int64        | 0            | 0.0%       | Mã số định danh của thương hiệu                                   |
| brand_name         | str          | 0            | 0.0%       | Tên của thương hiệu/hãng mỹ phẩm (Ví dụ: Rare Beauty)             |
| loves_count        | int64        | 0            | 0.0%       | Số lượng lượt người dùng thả tim/yêu thích trên website           |
| rating             | float64      | 278          | 3.3%       | Điểm đánh giá trung bình từ khách hàng (thang điểm 1-5 sao)       |
| reviews            | float64      | 278          | 3.3%       | Tổng số lượt đánh giá viết về sản phẩm này                        |
| size               | str          | 1.631        | 19.2%      | Thể tích/trọng lượng đóng gói (Ví dụ: 1.7 oz/ 50 mL)              |
| variation_type     | str          | 1.444        | 17.0%      | Loại biến thể của sản phẩm (Ví dụ: Size, Color, Scent)            |
| variation_value    | str          | 1.598        | 18.8%      | Giá trị định lượng cụ thể của biến thể (Ví dụ: Standard, Pink)    |
| variation_desc     | str          | 7.244        | 85.3%      | Mô tả chi tiết tông màu (chỉ có ở các sản phẩm Makeup có màu)     |
| ingredients        | str          | 945          | 11.1%      | Danh sách chi tiết các hoạt chất thành phần hóa học cấu thành     |
| price_usd          | float64      | 0            | 0.0%       | Giá bán hiện tại của sản phẩm tính bằng USD                       |
| value_price_usd    | float64      | 8.043        | 94.7%      | Tổng giá trị thực tế của set sản phẩm (chỉ có ở các Gift Set)     |
| sale_price_usd     | float64      | 8.224        | 96.8%      | Giá bán khuyến mãi nếu sản phẩm đang được giảm giá                |
| limited_edition    | int64        | 0            | 0.0%       | Đánh dấu phiên bản giới hạn (1 = Có, 0 = Không)                   |
| new                | int64        | 0            | 0.0%       | Đánh dấu sản phẩm mới lên kệ (1 = Có, 0 = Không)                  |
| online_only        | int64        | 0            | 0.0%       | Đánh dấu sản phẩm chỉ bán online trên website (1 = Có, 0 = Không) |
| out_of_stock       | int64        | 0            | 0.0%       | Đánh dấu sản phẩm tạm thời hết hàng (1 = Có, 0 = Không)           |
| sephora_exclusive  | int64        | 0            | 0.0%       | Đánh dấu sản phẩm độc quyền tại Sephora (1 = Có, 0 = Không)       |
| highlights         | str          | 2.207        | 26.0%      | Các nhãn đặc trưng nổi bật (Ví dụ: Best for Oily Skin, Vegan)     |
| primary_category   | str          | 0            | 0.0%       | Danh mục sản phẩm cấp 1 lớn nhất (Ví dụ: Skincare, Makeup)        |
| secondary_category | str          | 8            | 0.1%       | Danh mục cấp 2 (Ví dụ: Cleansers, Moisturizers)                   |
| tertiary_category  | str          | 990          | 11.7%      | Danh mục cấp 3 chi tiết nhất (Ví dụ: Face Wash & Cleansers)       |
| child_count        | int64        | 0            | 0.0%       | Số lượng biến thể con của sản phẩm                                |
| child_max_price    | float64      | 5.740        | 67.6%      | Giá bán cao nhất trong các biến thể con                           |
| child_min_price    | float64      | 5.740        | 67.6%      | Giá bán thấp nhất trong các biến thể con                          |

Trong đó quan trọng nhất:

| Cột                      | Ý nghĩa                                                       |
| ------------------------ | ------------------------------------------------------------- |
| product_id               | Mã định danh duy nhất của sản phẩm (khóa chính)               |
| product_name, brand_name | Tên sản phẩm, thương hiệu                                     |
| price_usd                | Giá tính bằng USD                                             |
| rating                   | Điểm đánh giá trung bình (1–5)                                |
| loves_count              | Số lượt yêu thích trên Sephora                                |
| primary_category         | Danh mục chính: Skincare, Makeup, Hair, Fragrance...          |
| highlights               | Tags đặc điểm: loại da phù hợp, công dụng, thành phần nổi bật |
| ingredients              | Danh sách đầy đủ thành phần hóa học                           |
Phân phối sản phẩm theo danh mục:
	- Skincare: 2.420 sản phẩm (28.5%)
	- Makeup: 2.369 sản phẩm (27.9%)
	- Hair: 1.464 sản phẩm
	- Fragrance: 1.432 sản phẩm
	- Bath & Body: 405 sản phẩm


### 1.2 review_csv: (5 files)
Mỗi file review_csv có 19 cột:

| Tên cột                  | Kiểu dữ liệu | Tỉ lệ null trung bình | Mô tả + chú thích nghiệp vụ                                                     |
| ------------------------ | ------------ | --------------------- | ------------------------------------------------------------------------------- |
| Unnamed: 0               | int64        | 0.0%                  | Chỉ số index phụ được tạo tự động khi xuất file thô (cần xóa khi clean)         |
| author_id                | str          | 0.0%                  | Mã định danh duy nhất của người viết đánh giá                                   |
| rating                   | int64        | 0.0%                  | Số điểm đánh giá khách hàng chấm cho sản phẩm (thang điểm 1-5 sao nguyên)       |
| is_recommended           | float64      | ~8.0%                 | Người dùng có khuyên dùng sản phẩm không (1 = Có, 0 = Không, null = không điền) |
| helpfulness              | float64      | ~44.0%                | Chỉ số hữu ích của đánh giá (số lượt bình chọn Có / Tổng số lượt bình chọn)     |
| total_feedback_count     | int64        | 0.0%                  | Tổng số người đã tham gia bình chọn tính hữu ích của review này                 |
| total_neg_feedback_count | int64        | 0.0%                  | Số lượng người bình chọn review này "Không hữu ích"                             |
| total_pos_feedback_count | int64        | 0.0%                  | Số lượng người bình chọn review này "Hữu ích"                                   |
| submission_time          | str          | 0.0%                  | Ngày, giờ khách hàng đăng tải bài đánh giá lên website                          |
| review_text              | str          | ~0.1%                 | Nội dung văn bản chi tiết bài review do người dùng viết                         |
| review_title             | str          | ~29.0%                | Tiêu đề tóm tắt của bài review (nhiều khách hàng thường bỏ qua cột này)         |
| skin_tone                | str          | ~13.0%                | Tông màu da của người đánh giá (Ví dụ: Fair, Light, Medium, Deep)               |
| eye_color                | str          | ~14.0%                | Màu mắt của người đánh giá (Ví dụ: Brown, Blue, Green)                          |
| skin_type                | str          | ~8.0%                 | Loại da người review (Ví dụ: oily, dry, combination, normal)                    |
| hair_color               | str          | ~17.0%                | Màu tóc của người đánh giá (Ví dụ: Black, Blonde, Brown)                        |
| product_id               | str          | 0.0%                  | Mã sản phẩm được đánh giá (Khóa ngoại kết nối trực tiếp với bảng Products)      |
| product_name             | str          | 0.0%                  | Tên sản phẩm được đánh giá (được sao chép từ bảng sản phẩm)                     |
| brand_name               | str          | 0.0%                  | Tên hãng sản xuất của sản phẩm đó                                               |
| price_usd                | float64      | 0.0%                  | Giá bán của sản phẩm tại thời điểm thu thập dữ liệu                             |

Phân phối rating (trong 100.000 mẫu khảo sát):
	- 5 sao: 68.742 (68.7%) 
	- 4 sao: 14.168 (14.2%)
	- 3 sao: 6.441 (6.4%)
	- 2 sao: 4.966 (5.0%)
	- 1 sao: 5.683 (5.7%)

Phân phối loại da của người đánh giá:
	- Combination (Da hỗn hợp): 48.3%
	- Dry (Da khô): 16.9%
	- Oily (Da dầu): 11.1%
	- Normal (Da thường): 11.1%
	- Unknown (Không khai): 12.7%

### 1.3. Hệ thống Recommendation (Gợi ý sản phẩm)
Project sử dụng 3 phương pháp gợi ý kết hợp:
###### A. Phương pháp 1: Rule-Based Scoring (Skin Quiz)
Người dùng trả lời 4 câu hỏi → hệ thống lọc sản phẩm theo logic 4 tầng:
- Tầng 1 — Lọc danh mục sản phẩm (BẮT BUỘC). Vd user chọn "Sữa rửa mặt" → chỉ lấy sản phẩm có tertiary_category  = "Face Wash & Cleansers" / "Toners" / "Exfoliators"
- Tầng 2 — Chấm điểm loại da (+3 điểm). Vd nếu là Da dầu → tìm highlights có "Best for Oily Skin" → + 3 điểm
- Tầng 3 — Chấm điểm tình trạng da (+2 điểm/concern). Vd user chọn "Mụn → tìm highlights có "Good for: Acne/Blemishes" → + 2 điểm
- Tầng 4 — Lọc giá + Sắp xếp. Lọc theo khoảng giá → sắp theo điểm cao nhất → rating → loves

Lý do chọn rule-based: Dễ giải thích, không cần training data lớn, kết quả ngay lập tức nhưng mà nó đúng ngữ nghĩa business.
###### B. Phương pháp 2: Content-Based Filtering
Tìm sản phẩm tương tự dựa trên nội dung sản phẩm (không cần user history):
- Vectorize cột highlights và ingredients bằng TF-IDF. 
- Tính độ tương đồng bằng Cosine Similarity. Cosine Similarity đo góc giữa 2 vector: giá trị từ 0 đến 1, càng gần 1 càng giống nhau.
- Khi xem sản phẩm A → gợi ý 10 sản phẩm giống A nhất
###### C. Phương pháp 3: Collaborative Filtering
Gợi ý dựa trên hành vi người dùng tương tự:
- Dùng ma trận User × Product
- Áp dụng SVD (Singular Value Decomposition) từ thư viện Surprise. SVD là kỹ thuật giảm chiều dữ liệu (dimensionality reduction), tìm ra các ẩn nhân tố (latent factors) đại diện cho sở thích người dùng.
- Nếu user A và user B có cùng loại da và thích các sản phẩm giống nhau → gợi ý sản phẩm B đã mua cho A

File: 6 file (product_info.csv và 5 file reviews_csv)

| File                 | Nội dung                     | Kích thước |
| -------------------- | ---------------------------- | ---------- |
| product_info.csv     | Thông tin của 8.494 sản phẩm | 7.5 MB     |
| reviews_0-250.csv    | 610.500 lượt đánh giá        | 269 MB     |
| reviews_250-500.csv  | 208.906 lượt đánh giá        | 95 MB      |
| reviews_500-750.csv  | 117.175 lượt đánh giá        | 53 MB      |
| reviews_750-1250.csv | 120.135 lượt đánh giá        | 55 MB      |
| reviews_1250-end.csv | 50.694 lượt đánh giá         | 23 MB      |

# 1. Review CSV

### **1. Danh sách đầy đủ các file CSV**
#### A. product_info.csv (Thông tin sản phẩm)

| Thuộc tính  | Giá trị                         |
| ----------- | ------------------------------- |
| Kích thước  | 7.5 MB                          |
| Số dòng     | 8.494 sản phẩm                  |
| Số cột      | 27 cột                          |
| Primary key | product_id (định danh duy nhất) |

Bảng mô tả đầy đủ cấu trúc dữ liệu sản phẩm (product_info.csv):

| STT | Tên cột            | Kiểu dữ liệu | Số dòng null | Tỉ lệ null | Ý nghĩa & Mô tả nghiệp vụ                                                               |
| --- | ------------------ | ------------ | ------------ | ---------- | --------------------------------------------------------------------------------------- |
| 1   | product_id         | str          | 0            | 0.0%       | Mã định danh duy nhất của sản phẩm (Ví dụ: `P473671`) — Primary Key                     |
| 2   | product_name       | str          | 0            | 0.0%       | Tên thương mại đầy đủ của sản phẩm                                                      |
| 3   | brand_id           | int64        | 0            | 0.0%       | Mã số định danh của thương hiệu                                                         |
| 4   | brand_name         | str          | 0            | 0.0%       | Tên của thương hiệu/hãng mỹ phẩm (Ví dụ: `Rare Beauty`)                                 |
| 5   | loves_count        | int64        | 0            | 0.0%       | Số lượng lượt người dùng thả tim/yêu thích trên website                                 |
| 6   | rating             | float64      | 278          | 3.3%       | Điểm đánh giá trung bình từ khách hàng (thang điểm 1-5 sao)                             |
| 7   | reviews            | float64      | 278          | 3.3%       | Tổng số lượt đánh giá viết về sản phẩm này                                              |
| 8   | size               | str          | 1.631        | 19.2%      | Thể tích/trọng lượng đóng gói (Ví dụ: 1.7 oz/ 50 mL)                                    |
| 9   | variation_type     | str          | 1.444        | 17.0%      | Loại biến thể của sản phẩm (Ví dụ: Size, Color, Scent)                                  |
| 10  | variation_value    | str          | 1.598        | 18.8%      | Giá trị định lượng cụ thể của biến thể (Ví dụ: Standard, Pink)                          |
| 11  | variation_desc     | str          | 7.244        | 85.3%      | Mô tả chi tiết tông màu (chỉ có ở các sản phẩm Makeup có màu)                           |
| 12  | ingredients        | str          | 945          | 11.1%      | Danh sách chi tiết các hoạt chất thành phần hóa học cấu thành                           |
| 13  | price_usd          | float64      | 0            | 0.0%       | Giá bán hiện tại của sản phẩm tính bằng USD                                             |
| 14  | value_price_usd    | float64      | 8.043        | 94.7%      | Tổng giá trị thực tế của set sản phẩm (chỉ có ở các Gift Set)                           |
| 15  | sale_price_usd     | float64      | 8.224        | 96.8%      | Giá bán khuyến mãi nếu sản phẩm đang được giảm giá                                      |
| 16  | limited_edition    | int64        | 0            | 0.0%       | Đánh dấu phiên bản giới hạn (1 = Có, 0 = Không)                                         |
| 17  | new                | int64        | 0            | 0.0%       | Đánh dấu sản phẩm mới lên kệ (1 = Có, 0 = Không)                                        |
| 18  | online_only        | int64        | 0            | 0.0%       | Đánh dấu sản phẩm chỉ bán online trên website (1 = Có, 0 = Không)                       |
| 19  | out_of_stock       | int64        | 0            | 0.0%       | Đánh dấu sản phẩm tạm thời hết hàng (1 = Có, 0 = Không)                                 |
| 20  | sephora_exclusive  | int64        | 0            | 0.0%       | Đánh dấu sản phẩm độc quyền tại Sephora (1 = Có, 0 = Không)                             |
| 21  | highlights         | str          | 2.207        | 26.0%      | Các nhãn đặc trưng nổi bật (Ví dụ: Best for Oily Skin, Vegan)                           |
| 22  | primary_category   | str          | 0            | 0.0%       | Danh mục sản phẩm cấp 1 lớn nhất (Ví dụ: Skincare, Makeup)                              |
| 23  | secondary_category | str          | 8            | 0.1%       | Danh mục cấp 2 (Ví dụ: Cleansers, Moisturizers)                                         |
| 24  | tertiary_category  | str          | 990          | 11.7%      | Danh mục cấp 3 chi tiết nhất (Ví dụ: Face Wash & Cleansers)                             |
| 25  | child_count        | int64        | 0            | 0.0%       | Số lượng biến thể con của sản phẩm                                                      |
| 26  | child_max_price    | float64      | 5.740        | 67.6%      | Giá bán cao nhất trong các biến thể con                                                 |
| 27  | child_min_price    | float64      | 5.740        | 67.6%      | Giá bán thấp nhất trong các biến thể con                                                |

#### B. reviews_csv (Đánh giá của người dùng - 5 file)

| Thuộc tính    | Giá trị                   |
| ------------- | ------------------------- |
| Số lượng file | 5 file CSV chia nhỏ       |
| Tổng số dòng  | 1.107.410 dòng reviews    |
| Số cột        | 19 cột                    |
| Liên kết      | product_id (Forgence key) |

**Bảng mô tả đầy đủ cấu trúc dữ liệu đánh giá (5 file reviews_csv):**

| STT | Tên cột                  | Kiểu dữ liệu | Tỉ lệ null | Ý nghĩa & Mô tả nghiệp vụ                                                      |
| --- | ------------------------ | ------------ | ---------- | ------------------------------------------------------------------------------ |
| 1   | Unnamed: 0               | int64        | 0.0%       | Chỉ số index phụ tạo tự động khi xuất file thô (bị loại bỏ khi clean)          |
| 2   | author_id                | str          | 0.0%       | Mã định danh duy nhất của người viết đánh giá                                  |
| 3   | rating                   | int64        | 0.0%       | Số điểm đánh giá khách hàng chấm cho sản phẩm (thang điểm 1-5 sao nguyên)      |
| 4   | is_recommended           | float64      | ~8.0%      | Đánh giá khách hàng có khuyên dùng không (1 = Có, 0 = Không, null = trung lập) |
| 5   | helpfulness              | float64      | ~44.0%     | Tỉ lệ đánh giá có ích từ cộng đồng (số lượt bình chọn Có / Tổng số bình chọn)  |
| 6   | total_feedback_count     | int64        | 0.0%       | Tổng số lượt bình chọn tính hữu ích của review này                             |
| 7   | total_neg_feedback_count | int64        | 0.0%       | Số lượng người bình chọn review này "Không hữu ích"                            |
| 8   | total_pos_feedback_count | int64        | 0.0%       | Số lượng người bình chọn review này "Hữu ích"                                  |
| 9   | submission_time          | str          | 0.0%       | Thời điểm khách hàng đăng bài đánh giá lên website                             |
| 10  | review_text              | str          | ~0.1%      | Nội dung văn bản chi tiết bài review do người dùng viết                        |
| 11  | review_title             | str          | ~29.0%     | Tiêu đề tóm tắt của bài review (nhiều khách hàng bỏ qua)                       |
| 12  | skin_tone                | str          | ~13.0%     | Tông màu da của người đánh giá (Ví dụ: Fair, Light, Medium, Deep)              |
| 13  | eye_color                | str          | ~14.0%     | Màu mắt của người đánh giá (Ví dụ: Brown, Blue, Green)                         |
| 14  | skin_type                | str          | ~8.0%      | Loại da người đánh giá (Ví dụ: oily, dry, combination, normal)                 |
| 15  | hair_color               | str          | ~17.0%     | Màu tóc của người đánh giá (Ví dụ: Black, Blonde, Brown)                       |
| 16  | product_id               | str          | 0.0%       | Mã sản phẩm được đánh giá. (Khóa ngoại kết nối sang bảng Products)             |
| 17  | product_name             | str          | 0.0%       | Tên sản phẩm được đánh giá (sao chép trực tiếp từ bảng sản phẩm)               |
| 18  | brand_name               | str          | 0.0%       | Tên hãng sản xuất của sản phẩm đó                                              |
| 19  | price_usd                | float64      | 0.0%       | Giá bán của sản phẩm tại thời điểm thu thập dữ liệu                            |

#### **C. Mối quan hệ giữa các file Review và Product**

Mối liên kết giữa bảng thông tin sản phẩm (product_info.csv) và các bài đánh giá được thiết lập thông qua cột product_id, đóng vai trò là khóa ngoại kết nối các bài đánh giá với sản phẩm tương ứng. Để tối ưu hóa hiệu năng đọc (Read-heavy) của hệ thống, cơ sở dữ liệu đã áp dụng kỹ thuật phi chuẩn hóa (Denormalization) bằng cách sao chép trực tiếp thông tin tên sản phẩm, tên thương hiệu và giá bán vào từng dòng review. Thiết kế này giúp hiển thị nhanh các bài đánh giá kèm thông tin sản phẩm trên giao diện người dùng mà không cần ghép bảng (JOIN) phức tạp, giúp tăng tốc độ phản hồi thực tế của hệ thống. Bên cạnh đó, trường thông tin loại da (skin_type) đi kèm trong các bài đánh giá chính là cầu nối quan trọng để liên kết trải nghiệm người dùng với thuộc tính sản phẩm, làm nền tảng cho việc huấn luyện và cá nhân hóa gợi ý theo từng loại da.

#### **D. Mối quan hệ giữa 5 file reviews_csv có liên quan đến nhau hay không**

Xét về cách tổ chức, 5 file dữ liệu đánh giá (từ reviews_0-250.csv đến reviews_1250-end.csv) được chia cắt theo phương pháp phân mảnh ngang (Horizontal Partitioning) dựa trên danh sách sản phẩm. 

Cụ thể, mỗi file review chứa toàn bộ các đánh giá của một tập hợp sản phẩm riêng biệt (ví dụ: file đầu tiên chứa đánh giá của 250 sản phẩm đầu). Do đó, về mặt sản phẩm (product_id), các file review này hoàn toàn độc lập và không có sự trùng lặp sản phẩm chéo giữa các file.

Tuy nhiên về mặt hành vi người dùng, 5 file review này có mối liên hệ mật thiết và giao thoa với nhau. Một khách hàng (xác định qua author_id) có thể mua nhiều loại mỹ phẩm khác nhau và viết đánh giá cho các sản phẩm nằm rải rác ở nhiều file review khác nhau. Khi xây dựng mô hình gợi ý cộng tác Collaborative Filtering (SVD), sự giao thoa người dùng này vô cùng quan trọng. Nếu huấn luyện mô hình riêng lẻ trên từng file review, hệ thống sẽ bỏ lỡ toàn bộ hành vi mua chéo của khách hàng, làm suy giảm nghiêm trọng độ chính xác của các gợi ý cá nhân hóa. Do đó, việc gộp cả 5 file review thành một tập dữ liệu hợp nhất là bắt buộc để mô hình AI có thể hiểu được trọn vẹn hành vi tiêu dùng của khách hàng.

# 2. Null table
### **2.1  product_info.csv: 14 cột có null / 27 cột tổng**
##### A. highlights: 
Nhãn đặc trưng sản phẩm (ví dụ: Best for Oily Skin, Vegan, etc). Thiếu dẫn đến ko filter được loại da -> recommendation sai (26.0% - 2.207 dòng)
- Ảnh hưởng cụ thể:
	- Lỗi thuật toán Quiz: Thuật toán Quiz chấm điểm sản phẩm theo 4 tầng (Tầng 1: Lọc danh mục, Tầng 2: Điểm loại da, Tầng 3: Điểm concern/tình trạng da, Tầng 4: Điểm rating/popularity).
	- Kết quả: 26% sản phẩm có thể bị lẫn vào top mà không phù hợp loại da

**Table: Bảng tổng hợp data thiếu của highlights**

| Danh mục chính                 | Số sản phẩm thiếu highlights | Tổng số sản phẩm | Tỉ lệ thiếu (%) |
| ------------------------------ | ---------------------------- | ---------------- | --------------- |
| Skincare (Chăm sóc da)         | 417                          | 2.420            | 17.2%           |
| Makeup (Trang điểm)            | 738                          | 2.369            | 31.2%           |
| Fragrance (Nước hoa)           | 548                          | 1.432            | 38.3%           |
| Hair (Chăm sóc tóc)            | 255                          | 1.464            | 17.4%           |
| Bath & Body (Tắm & Cơ thể)     | 119                          | 405              | 29.4%           |
| Men (Nam giới)                 | 47                           | 60               | 78.3%           |
| Mini Size (Sản phẩm nhỏ)       | 52                           | 288              | 18.1%           |
| Tools & Brushes (Dụng cụ & Cọ) | 27                           | 52               | 51.9%           |
| Gifts (Quà tặng)               | 4                            | 4                | 100.0%          |

**Hướng xử lý**: Áp dụng phương pháp luật dựa trên từ khóa (Rule-based) quét qua tên sản phẩm (product_name) và bảng thành phần (ingredients):
  * Nếu chứa các từ khóa như "oil-free", "mattifying", "purifying" -> Tự động gán nhãn Best for Oily Skin.
  * Nếu chứa "hydrating", "moisturizing", "nourishing" -> Tự động gán nhãn Best for Dry Skin.
  * Nếu không tìm thấy từ khóa, gán nhãn mặc định an toàn dựa trên danh mục chính (primary_category).
* Code sử dụng:
```python
SKIN_TYPE_KEYWORDS = {
    "oily":        ["oil-free", "mattifying", "purifying", "balancing"],
    "dry":         ["hydrating", "moisturizing", "nourishing", "rich cream"],
    "sensitive":   ["gentle", "fragrance-free", "hypoallergenic", "calming"],
    "combination": ["balancing", "pore-minimizing"],
}

def infer_highlights(product_name, ingredients):
    inferred = []
    text = (str(product_name) + " " + str(ingredients)).lower()
    for skin, keywords in SKIN_TYPE_KEYWORDS.items():
        if any(kw in text for kw in keywords):
            inferred.append(f"Best for {skin.title()} Skin")
    return inferred if inferred else None
```


##### B. ingredients: 
Danh sách các thành phần của sản phẩm. Thiếu làm ko phân tích hoạt chất, không dùng Content Based Filtering (11.1% - 945 dòng)
- Ảnh hưởng cụ thể:
	- Không chạy được gợi ý: Nếu thiếu dữ liệu ingredients (945 sản phẩm, chiếm 11.1%), mô hình TF-IDF (Term Frequency-Inverse Document Frequency) không có dữ liệu đầu vào để tính vector độ tương đồng. Kết quả là 11.1% sản phẩm này bị loại bỏ hoàn toàn khỏi hệ thống gợi ý dựa trên thành phần.
	- Tác động tiêu cực đối với Skincare: Skincare là nhóm sản phẩm mà khách hàng quan tâm đến thành phần nhiều nhất để tránh kích ứng và chọn hoạt chất phù hợp. Có 134/2.420 sản phẩm Skincare (5.5%) không có dữ liệu thành phần, gây ra ảnh hưởng:
		- Thuật toán Content Based Filtering không thể đề xuất sản phẩm thay thế có công thức tương đồng cho 134 sản phẩm Skincare này.
		- Chatbot AI khi nhận câu hỏi của người dùng như "Sản phẩm này có chứa cồn không?" hoặc khi tra cứu trên National Library of Medicine để phân tích độ an toàn sẽ không thể trả lời do dữ liệu bị trống.
- Chú ý: Fragrance (93 sản phẩm) : hợp lý vì nước hoa ko công bố công thức theo luật sở hữu trí tuệ

**Table: Bảng tổng hợp data thiếu của ingredients**

| Danh mục chính (primary_category) | Số sản phẩm thiếu ingredients | Tổng số sản phẩm | Tỉ lệ thiếu (%) |
| --------------------------------- | ----------------------------- | ---------------- | --------------- |
| Makeup (Trang điểm)               | 336                           | 2.369            | 14.2%           |
| Hair (Chăm sóc tóc)               | 190                           | 1.464            | 13.0%           |
| Fragrance (Nước hoa)              | 177                           | 1.432            | 12.4%           |
| Skincare (Chăm sóc da)            | 134                           | 2.420            | 5.5%            |
| Tools & Brushes (Dụng cụ & Cọ)    | 50                            | 52               | 96.2%           |
| Bath & Body (Tắm & Cơ thể)        | 31                            | 405              | 7.7%            |
| Mini Size (Sản phẩm nhỏ)          | 22                            | 288              | 7.6%            |
| Gifts (Quà tặng)                  | 4                             | 4                | 100.0%          |
| Men (Nam giới)                    | 1                             | 60               | 1.7%            |
*Lưu ý: Nhóm Tools & Brushes thiếu 96.2% và Gifts thiếu 100% là hợp lý vì cọ trang điểm, máy rửa mặt hay set quà tặng không có công thức thành phần hóa học

**Hướng xử lý:**
  * Điền giá trị mặc định là "No ingredient data available" để tránh lỗi crash hệ thống khi parse dữ liệu trống.
  * Tạo cột boolean has_ingredients = True/False để đánh dấu.
  * Khi huấn luyện mô hình TF-IDF, chỉ đưa vào các sản phẩm có has_ingredients = True, tránh việc so sánh các sản phẩm thiếu thành phần với nhau gây ra gợi ý sai lệch.
##### C. tertiary_category: 
Tầng 1 Quiz bị lỗi -> ko tìm được loại sản phẩm cụ thể (11.7% - 990 dòng)
- Ảnh hưởng cụ thể:
	- Tầng 1 của Quiz lọc sản phẩm theo danh mục cấp 3 (tertiary_category) để đảm bảo người dùng nhận đúng loại sản phẩm họ chọn (ví dụ: khi chọn "Sữa rửa mặt", hệ thống sẽ tìm các sản phẩm có tertiary_category là "Face Wash & Cleansers").
	- Nếu tertiary_category bị null, sản phẩm đó sẽ không thể được khớp ở bước lọc danh mục này, dẫn đến kết quả trả về bị thiếu hoặc không đúng loại sản phẩm cần tìm.
*Giải thích: tertiary_category là third category 

![[Screenshot 2026-06-14 at 4.16.54 PM.png]]

**Table: Bảng tổng hợp data thiếu của tertiary_category**

| Danh mục chính (primary_category) | Số sản phẩm thiếu tertiary_category | Tổng số sản phẩm | Tỉ lệ thiếu (%) |
| --------------------------------- | ----------------------------------- | ---------------- | --------------- |
| Skincare (Chăm sóc da)            | 380                                 | 2.420            | 15.7%           |
| Mini Size (Sản phẩm nhỏ)          | 288                                 | 288              | 100.0%          |
| Makeup (Trang điểm)               | 153                                 | 2.369            | 6.5%            |
| Hair (Chăm sóc tóc)               | 119                                 | 1.464            | 8.1%            |
| Bath & Body (Tắm & Cơ thể)        | 28                                  | 405              | 6.9%            |
| Fragrance (Nước hoa)              | 16                                  | 1.432            | 1.1%            |
| Gifts (Quà tặng)                  | 4                                   | 4                | 100.0%          |
| Men (Nam giới)                    | 1                                   | 60               | 1.7%            |
| Tools & Brushes (Dụng cụ & Cọ)    | 1                                   | 52               | 1.9%            |
**Hướng xử lý**: Áp dụng ánh xạ từ danh mục cấp 2 (secondary_category) kết hợp tìm kiếm từ khóa trong tên sản phẩm bằng Regex:
  * Nếu danh mục cấp 2 là Moisturizers -> Gán danh mục cấp 3 tương ứng là Face Moisturizers.
  * Nếu là nhóm Mini Size hoặc Gifts (thiếu 100%), dùng Regex quét tên sản phẩm để tìm các từ khóa đặc trưng (như "perfume", "mascara", "cream") để gán danh mục cấp 3 thích hợp.
* Code sử dụng:
```python
SECONDARY_TO_TERTIARY = {
    "Moisturizers":   "Face Moisturizers",
    "Cleansers":      "Face Wash & Cleansers",
    "Serums":         "Face Serums",
    "Toners":         "Toners",
    "Eye Care":       "Eye Cream & Treatments",
    "Sunscreen":      "Face Sunscreen",
}
df["tertiary_category"] = df.apply(
    lambda r: SECONDARY_TO_TERTIARY.get(r["secondary_category"], r["secondary_category"])
    if pd.isnull(r["tertiary_category"]) else r["tertiary_category"], axis=1
)
```

##### D. rating: 
Điểm đánh giá trung bình từ người dùng (1-5). Thiếu làm không sắp xếp sản phẩm theo điểm -> bị loại khỏi recommendation (3.3% - 278 dòng)
- Ảnh hưởng cụ thể:
	-  Sản phẩm không có rating → bị xếp cuối hoặc loại khỏi recommendation dù sản phẩm tốt (vì sp mới)

**Hướng xử lý**: Áp dụng thuật toán Bayesian Average (Trung bình Bayes):
  * Giả lập mỗi sản phẩm mới có sẵn 10 lượt review với số điểm bằng chính điểm trung bình toàn sàn là 4.2 sao.
  * Điểm số này giúp sản phẩm có cơ hội hiển thị, khi có review thật thì trọng số ảo sẽ giảm dần.
*  Code sử dụng:
```python
GLOBAL_MEAN = df_p["rating"].mean()  # = 4.2
MIN_REVIEWS = 10
df_p["rating_adjusted"] = df_p.apply(
    lambda r: GLOBAL_MEAN if pd.isnull(r["rating"])
    else (r["reviews"] * r["rating"] + MIN_REVIEWS * GLOBAL_MEAN) / (r["reviews"] + MIN_REVIEWS),
    axis=1
)
```

##### E. reviews: 
Tổng số lượng đánh giá của sản phẩm. Thiếu làm không biết sản phẩm có review chưa (3.3% - 278 dòng)
##### F. size: 
Thể tích/kích thước đóng gói (ví dụ: "1.7 oz/ 50 mL"), thiếu làm UI không hiển thị được kích thước (19.2% - 1.631 dòng)
##### G. variation_type and variation_value: 
Loại biến thể của sản phẩm (ví dụ: Size, Color) và giá trị cụ thể của biến thể (ví dụ: "Standard", "1.7 oz"). Thiếu làm không hiển thị được bộ lọc biến thể (17.0% - 1.444 dòng and 18.8% - 1.598 dòng)
##### H. variation_desc:
Mô tả chi tiết biến thể màu sắc -> Chỉ dành cho sản phẩm màu, đa số sản phẩm không cần => Để nguyên null, chỉ dùng khi variation_type = Color (85.3% - 7.244 dòng) 
##### I. secondary_category: 
Chỉ ảnh hưởng rất nhỏ đến phân loại chính -> Gán theo primary_category (0.1% - 8 dòng)
##### J. value_price_usd: 
Giá trị thực tế của set (thường cao hơn giá bán) -> Chỉ dùng cho Gift Set hoặc sản phẩm lẻ bình thường để null là đúng -> Để nguyên null (94.7%- 8.043 dòng)
##### K. sale_price_usd: 
Là giá bán khuyến mãi (nếu có). Nhưng chỉ 270 sản phẩm đang sale, còn lại null là đúng (96.8% - 8.224 dòng)
##### L. child_max_price: 
Giá cao nhất trong các biến thể con, chỉ sản phẩm có biến thể con mới có thôi -> Để nguyên null (67.6% - 5.740 dòng)
##### M. child_min_price: 
Giá thấp nhất trong các biến thể con -> chỉ sản phẩm có biến thể con mới có thôi -> Để nguyên null (67.6% - 5.740 dòng)


### **2.2  5 file reviews_csv: 8 cột có null / 19 cột tổng**
##### A. skin_type: 
Loại da của người review (Oily, Dry, Combination, Normal). Nhưng thiếu thì ko biết loại da người review → Collaborative Filtering kém chính xác (10.2% - 111.557 dòng)
- Ảnh hưởng cụ thể:
	- Collaborative Filtering dựa trên người cùng loại da → mất 10.2% dữ liệu training
	- Nếu filter reviews theo loại da để tính avg rating → kết quả không đủ mẫu
**Hướng xử lý**:
  * Gán nhãn mặc định là unknown để vẫn giữ lại bài review phục vụ hiển thị UI và tính điểm rating trung bình toàn diện của sản phẩm.
  * Khi huấn luyện mô hình Collaborative Filtering, loại bỏ toàn bộ các dòng review có skin_type == "unknown" để đảm bảo độ chính xác cao nhất cho hệ thống gợi ý cá nhân hóa.
##### B. is_recommended: 
Người review có khuyên dùng không (1.0 = Có, 0.0 = Không). Thiếu nhãn "có giới thiệu không" → ảnh hưởng nếu dùng làm target cho model (15.3% - 167.988 dòng)
- Ảnh hưởng cụ thể:
	- Nếu dùng is_recommended làm feature cho sentiment model → mất 15.3% dữ liệu

**Hướng xử lý**: Suy luận logic dựa trên điểm số đánh giá (`rating`) của chính bài review đó:
  * Nếu rating >= 4.0 -> Gán is_recommended = 1.0.
  * Nếu rating <= 2.0 -> Gán is_recommended = 0.0.
  * Nếu rating == 3.0 (trung lập) -> Giữ nguyên null để tránh sai lệch dữ liệu huấn luyện.
##### C. review_title: 
Tiêu đề bài đánh giá. Thiếu làm hiển thị UI thiếu tiêu đề -> Gán chuỗi rỗng "" hoặc cắt 10 từ đầu của review_text (28.4% - 310.654 dòng)
##### D. skin_tone: 
Tông màu da người review (Fair, Light, Medium, Deep...). Thiếu nên ko đủ để lọc theo tông da -> Gán "unknown" là được (15.6% - 170.539 dòng)
##### E. eye_color: 
Màu mắt của người review. Cột ít dùng trong recommendation -> Gán "unknown" là được (19.2% - 209.628 dòng)
##### F. hair_color: 
Màu tóc của người review. Chỉ cần thiết khi gợi ý sản phẩm tóc -> Gán "unknown" là được (20.7% - 226.768 dòng)
##### G. helpfulness: 
Chỉ số hữu ích của review. Lý do null: 55.1% bài review chưa có ai vote (total_feedback_count = 0) nên phép chia bị lỗi (51.3% - 561.592 dòng)
##### H. review_text: 
Nội dung văn bản chi tiết bài review, thiếu ít -> Drop các dòng này vì tỉ lệ rất nhỏ (0.1% - 1.444 dòng)

### 2.3 Để nguyên Null
* variation_desc (85.3%): Chỉ cần khi sản phẩm có biến thể màu sắc. Giữ nguyên null.
* value_price_usd (94.7%): Chỉ có ở set quà tặng (Gift Set). Giữ nguyên null.
* sale_price_usd (96.8%): Chỉ điền khi sản phẩm có chương trình giảm giá. Giữ nguyên null (tự động suy ra is_on_sale = False).
* child_max_price / child_min_price (67.6%): Chỉ có ở sản phẩm có biến thể con. Giữ nguyên null.
* helpfulness (51.3%): Null khi chưa có ai vote hữu ích (tổng số vote = 0). Gán bằng `0.0`.
* review_title (28.4%): Gán chuỗi rỗng "" hoặc cắt lấy 10 từ đầu của review_text để hiển thị UI.
* skin_tone, eye_color, hair_color: Gán nhãn "unknown".
* size, variation_type, variation_value: Gán nhãn "N/A", "Single", "Standard".

# 3. Clean table
### **3.1  product_info.csv: Kết quả làm sạch & chuẩn hóa**
##### A. Loại bỏ trùng lặp và bản ghi lỗi:
- **Mục tiêu**: Đảm bảo định danh duy nhất của sản phẩm và loại bỏ các dữ liệu giá bán không hợp lệ.
- **Hướng xử lý**: Loại bỏ các dòng trùng lặp dựa trên khóa chính `product_id` (chỉ giữ bản ghi đầu tiên), lọc bỏ các sản phẩm có `price_usd` nhỏ hơn hoặc bằng 0.
- **Code sử dụng**:
```python
df_prod = df_prod.drop_duplicates(subset="product_id", keep="first")
df_prod = df_prod[df_prod["price_usd"] > 0]
```
- **Evidence**:
  * Số lượng dòng trùng lặp đã xóa: 0 sản phẩm.
  * Số lượng sản phẩm có giá không hợp lệ (<= 0) bị loại bỏ: 0 sản phẩm.
  * Tổng số lượng sản phẩm sau bước này được giữ nguyên ở mức 8.494 dòng.

##### B. Điền khuyết và tính toán rating hiệu chỉnh:
- **Mục tiêu**: Khắc phục lỗi thiếu rating/reviews cho sản phẩm mới và tạo điểm số công bằng dựa trên độ tin cậy của lượt đánh giá.
- **Hướng xử lý**: Điền khuyết `reviews` bằng 0, điền khuyết `rating` bằng điểm trung bình toàn sàn (global mean = 4.19). Sau đó áp dụng công thức Bayesian Average với ngưỡng tối thiểu là 10 reviews để tính `rating_adjusted`.
- **Code sử dụng**:
```python
df_prod["reviews"] = df_prod["reviews"].fillna(0).astype(int)
global_mean = df_prod["rating"].mean()
df_prod["rating"] = df_prod["rating"].fillna(global_mean)

min_reviews = 10
df_prod["rating_adjusted"] = df_prod.apply(
    lambda r: global_mean if r["reviews"] == 0
    else (r["reviews"] * r["rating"] + min_reviews * global_mean) / (r["reviews"] + min_reviews),
    axis=1
)
```
- **Evidence**:
  * Điểm trung bình toàn sàn được tính toán và áp dụng: 4.19 sao.
  * Cột `rating_adjusted` được sinh ra thành công cho 8.494 dòng sản phẩm, giúp hạ điểm ảo của các sản phẩm ít review và giữ điểm ổn định cho sản phẩm nhiều review.

##### C. Xử lý điền khuyết highlights & danh mục cấp 3 (tertiary_category):
- **Mục tiêu**: Khôi phục các trường dữ liệu cốt lõi phục vụ cho bộ lọc thuộc tính loại da và lọc sản phẩm theo nhu cầu của người dùng trong hệ thống gợi ý Quiz.
- **Hướng xử lý**:
  * Với `highlights`: Quét qua tên sản phẩm và bảng thành phần tìm từ khóa da để gán nhãn loại da tương ứng. Nếu không tìm thấy, gán nhãn mặc định an toàn dựa trên danh mục lớn (`primary_category`).
  * Với `tertiary_category`: Ánh xạ từ danh mục cấp 2 (`secondary_category`) hoặc dùng Regex tìm từ khóa đặc trưng trong tên sản phẩm (như "cream", "mascara", "shampoo") để điền danh mục cấp 3 tương ứng.
- **Code sử dụng**:
```python
# highlights: quét từ khóa tìm loại da
SKIN_TYPE_KEYWORDS = {
    "oily":        ["oil-free", "mattifying", "purifying", "balancing"],
    "dry":         ["hydrating", "moisturizing", "nourishing", "rich cream"],
    "sensitive":   ["gentle", "fragrance-free", "hypoallergenic", "calming"],
    "combination": ["balancing", "pore-minimizing"],
}
PRIMARY_CATEGORY_DEFAULTS = {
    "Skincare": "[\"Best for Normal Skin\"]",
    "Makeup": "[\"Best for Normal Skin\"]",
    "Fragrance": "[\"Layerable Scent\"]",
    "Hair": "[\"Healthy Hair\"]"
}
def infer_highlights(row):
    raw_hl = row["highlights"]
    if pd.notnull(raw_hl) and str(raw_hl).strip() != "" and str(raw_hl) != "[]":
        return raw_hl
    inferred = []
    name_ing_text = (str(row["product_name"]) + " " + str(row["ingredients"])).lower()
    for skin, keywords in SKIN_TYPE_KEYWORDS.items():
        if any(kw in name_ing_text for kw in keywords):
            inferred.append(f"Best for {skin.title()} Skin")
    return str(inferred) if inferred else PRIMARY_CATEGORY_DEFAULTS.get(row["primary_category"], "[]")

# tertiary_category: mapping & regex
SECONDARY_TO_TERTIARY = {
    "Moisturizers":   "Face Moisturizers",
    "Cleansers":      "Face Wash & Cleansers",
    "Serums":         "Face Serums",
    "Toners":         "Toners",
    "Eye Care":       "Eye Cream & Treatments",
    "Sunscreen":      "Face Sunscreen",
    "Lip Care":       "Lip Treatments & Masks",
}
# (Áp dụng logic hàm infer_tertiary_category quét regex tên sản phẩm)
```
- **Evidence**:
  * Điền khuyết thành công 2.207 dòng null của `highlights` (khôi phục 26.0% dữ liệu).
  * Điền khuyết thành công 990 dòng null của `tertiary_category` (khôi phục 11.7% dữ liệu).

##### D. Chuẩn hóa chuỗi và sinh các thuộc tính phân tầng cho UI:
- **Mục tiêu**: Chuẩn hóa dữ liệu văn bản thô và chia nhóm dữ liệu định lượng thành các nhãn phân loại trực quan để hiển thị bộ lọc trên giao diện người dùng.
- **Hướng xử lý**:
  * Cắt bỏ khoảng trắng thừa đầu cuối của các cột văn bản chính.
  * Gán các giá trị mặc định cho cột phụ: `size` thành `"N/A"`, `variation_type` thành `"Single"`, `variation_value` thành `"Standard"`.
  * Sinh cột `is_on_sale` (1/0) dựa trên việc có giá khuyến mãi `sale_price_usd` hay không.
  * Chia nhóm khoảng giá `price_range` theo các mốc: 0-20 USD (Budget), 20-50 USD (Mid), 50-100 USD (Premium), >100 USD (Luxury).
  * Chia nhóm chất lượng sản phẩm `rating_tier` theo các mốc: <3 sao (Low), 3-4 sao (Average), 4-4.5 sao (Good), >4.5 sao (Excellent).
- **Code sử dụng**:
```python
df_prod["size"] = df_prod["size"].fillna("N/A")
df_prod["variation_type"] = df_prod["variation_type"].fillna("Single")
df_prod["variation_value"] = df_prod["variation_value"].fillna("Standard")
df_prod["is_on_sale"] = df_prod["sale_price_usd"].notna().astype(int)

df_prod["price_range"] = pd.cut(
    df_prod["price_usd"],
    bins=[0, 20, 50, 100, float("inf")],
    labels=["Budget (<$20)", "Mid ($20-50)", "Premium ($50-100)", "Luxury (>$100)"]
)
df_prod["rating_tier"] = pd.cut(
    df_prod["rating"],
    bins=[0, 3.0, 4.0, 4.5, 5.01],
    labels=["Low (<3)", "Average (3-4)", "Good (4-4.5)", "Excellent (>4.5)"]
)
```
- **Evidence**:
  * Các trường văn bản được đưa về dạng chuẩn.
  * Hai cột phân nhóm mới `price_range` và `rating_tier` được tạo lập thành công cho toàn bộ 8.494 sản phẩm, giúp UI dễ dàng hiển thị bộ lọc.

##### E. Làm sạch thành phần & đặc trưng cho mô hình AI:
- **Mục tiêu**: Chuẩn hóa văn bản thành phần và đặc trưng để đưa vào mô hình gợi ý dựa trên nội dung (Content-Based Filtering).
- **Hướng xử lý**:
  * Tạo cột boolean `has_ingredients` đánh dấu sản phẩm có thông tin thành phần hay không (để mô hình TF-IDF bỏ qua sản phẩm thiếu thành phần).
  * Chuyển đổi toàn bộ list thành phần `ingredients` và nhãn `highlights` thành dạng chuỗi văn bản sạch, viết thường, phân tách bằng dấu phẩy thông qua hàm parse làm sạch ký tự lạ.
- **Code sử dụng**:
```python
df_prod["ingredients"] = df_prod["ingredients"].fillna("No ingredient data available")
df_prod["has_ingredients"] = df_prod["ingredients"].apply(
    lambda x: 0 if x == "No ingredient data available" or pd.isna(x) else 1
)
df_prod["ingredients_clean"] = df_prod["ingredients"].apply(parse_ingredients)
df_prod["highlights_clean"]  = df_prod["highlights"].apply(parse_highlights)
```
- **Evidence**:
  * Tạo thành công hai cột sạch `ingredients_clean` và `highlights_clean` dùng trực tiếp để tạo vector TF-IDF cho hệ thống Recommender.
  * Kích thước cuối cùng của bảng sản phẩm đã clean là 8.494 dòng và 34 cột (tăng thêm 7 cột mới bao gồm các cột phân tầng và cột sạch cho AI).

### **3.2  5 file reviews_csv: Kết quả làm sạch & chuẩn hóa**
##### A. Loại bỏ trùng lặp và bản ghi rác:
- **Mục tiêu**: Loại bỏ dữ liệu trùng lặp khi gom 5 file review và lọc bỏ các bài review không hợp lệ.
- **Hướng xử lý**: Loại bỏ các dòng review trùng lặp hoàn toàn. Lọc bỏ các bài review có rating nằm ngoài khoảng [1, 5] sao hoặc có `product_id` không khớp với danh sách sản phẩm hợp lệ trong bảng products.
- **Code sử dụng**:
```python
df_rev = df_rev.drop_duplicates()
df_rev = df_rev[df_rev["rating"].between(1, 5)]
df_rev = df_rev[df_rev["product_id"].isin(valid_pids)]
```
- **Evidence**:
  * Đã phát hiện và xóa bỏ thành công 224 dòng review trùng lặp hoàn toàn.
  * Số lượng review có rating lỗi hoặc không khớp mã sản phẩm: 0 dòng.
  * Tổng số lượng review sau khi làm sạch tinh gọn từ 1.094.411 dòng xuống còn 1.094.187 dòng.

##### B. Điền khuyết và chuẩn hóa thuộc tính người dùng:
- **Mục tiêu**: Đảm bảo các trường thông tin phụ của người đánh giá không bị null để đồng nhất khi hiển thị và lọc theo thuộc tính trên UI.
- **Hướng xử lý**: Điền khuyết các cột thông tin phụ về người dùng gồm `skin_type`, `skin_tone`, `hair_color`, `eye_color` thành giá trị `"unknown"`.
- **Code sử dụng**:
```python
for col in ["skin_type", "skin_tone", "hair_color", "eye_color"]:
    df_rev[col] = df_rev[col].fillna("unknown")
```
- **Evidence**:
  * Toàn bộ các giá trị thiếu ở các trường thông tin cá nhân của người review được chuyển về `"unknown"`. Khi huấn luyện mô hình gợi ý cộng tác Collaborative Filtering (SVD), hệ thống sẽ chủ động loại bỏ các dòng có `skin_type == "unknown"` để đảm bảo độ chính xác của mô hình.

##### C. Xử lý suy luận giá trị khuyên dùng (is_recommended):
- **Mục tiêu**: Phục hồi các trường thông tin khuyên dùng bị thiếu dựa trên đánh giá điểm số (rating) thực tế của bài review.
- **Hướng xử lý**: Nếu `is_recommended` bị null, thực hiện suy luận logic: rating >= 4 sao -> khuyên dùng (`1.0`), rating <= 2 sao -> không khuyên dùng (`0.0`), rating = 3 sao -> giữ nguyên null để đảm bảo tính trung lập.
- **Code sử dụng**:
```python
def infer_is_recommended(row):
    rec = row["is_recommended"]
    if pd.notnull(rec):
        return rec
    rating = row["rating"]
    if rating >= 4:
        return 1.0
    elif rating <= 2:
        return 0.0
    return np.nan
df_rev["is_recommended"] = df_rev.apply(infer_is_recommended, axis=1)
```
- **Evidence**:
  * Tỉ lệ thiếu của trường khuyên dùng giảm mạnh, giúp khôi phục các nhãn quan trọng để hiển thị trên giao diện hoặc phân tích cảm xúc (sentiment analysis).

##### D. Chuẩn hóa tiêu đề review và chỉ số hữu ích:
- **Mục tiêu**: Khắc phục lỗi giao diện khi hiển thị tiêu đề trống và sửa lỗi phép chia cho chỉ số helpfulness của các review chưa được vote.
- **Hướng xử lý**:
  * Điền khuyết `review_title`: Lấy 10 từ đầu của `review_text` ghép thêm dấu `"..."`. Nếu không có text, gán mặc định `"No Title"`.
  * Điền khuyết `helpfulness`: Nếu `total_feedback_count == 0` (review chưa có ai vote), gán giá trị hữu ích bằng `0.0`.
- **Code sử dụng**:
```python
def infer_title(row):
    title = row["review_title"]
    if pd.notnull(title) and str(title).strip() != "":
        return title
    words = str(row["review_text"]).split()
    if words:
        return " ".join(words[:10]) + "..."
    return "No Title"

df_rev["review_title"] = df_rev.apply(infer_title, axis=1)
df_rev["helpfulness"] = df_rev.apply(
    lambda r: 0.0 if r["total_feedback_count"] == 0 or pd.isnull(r["helpfulness"]) else r["helpfulness"],
    axis=1
)
```
- **Evidence**:
  * 100% các bài review được gán tiêu đề đầy đủ, tránh lỗi khoảng trắng trên giao diện.
  * Chỉ số hữu ích `helpfulness` được xử lý logic chuẩn xác về `0.0` thay vì để giá trị null gây lỗi tính toán trung bình cộng.
  * Kích thước cuối cùng của bảng reviews đã làm sạch là 1.094.187 dòng và 18 cột (cột chỉ mục phụ `Unnamed: 0` bị loại bỏ).

# 4. Kết luận sau khi explore dữ liệu

Từ các kết quả phân tích dữ liệu ở trên, nhóm thực hiện đồ án đã rút ra một số đúc kết thực tế và phương hướng triển khai trực tiếp cho dự án này:

1. **Từ việc phân bố danh mục sản phẩm**:
   - **Đúc kết**: Nhóm chăm sóc da (Skincare) và trang điểm (Makeup) chiếm hơn 55% toàn bộ dữ liệu. Điểm đánh giá rating bị lệch phải rất lớn (phần lớn là 4 - 5 sao, trung bình toàn sàn là 4.19).
   - **Áp dụng cho đồ án**: Hệ thống gợi ý (Recommender System) của đồ án sẽ tập trung sâu nhất vào hai nhóm Skincare và Makeup này. Để tránh việc các sản phẩm mới chỉ có 1-2 đánh giá 5 sao bị đẩy lên đầu danh sách gợi ý một cách bất hợp lý, đồ án bắt buộc phải tính toán và sử dụng điểm rating hiệu chỉnh (Bayesian Average) thay vì dùng điểm rating thô của Sephora để sắp xếp độ phổ biến trên giao diện người dùng.

2. **Từ việc tỷ lệ null ở các cột quan trọng**:
   - **Đúc kết**: Highlights (thiếu 26.0%) và danh mục chi tiết tertiary_category (thiếu 11.7%) là hai trường bị trống nhiều nhất, trong khi đây lại là dữ liệu cốt lõi để người dùng lọc sản phẩm khi làm Quiz.
   - **Áp dụng cho đồ án**: Đồ án cần chú ý không được import trực tiếp dữ liệu thô này vào Database. Hệ thống bắt buộc phải chạy qua bước điền khuyết tự động (quét từ khóa trong tên/thành phần và ánh xạ danh mục cấp trên) trước khi đưa lên hiển thị trên giao diện người dùng (UI) và đưa vào các tầng lọc của thuật toán gợi ý Quiz, đảm bảo người dùng không bị lọc thiếu sản phẩm phù hợp.

3. **Từ việc phân chia 5 file review**:
   - **Đúc kết**: Dù Kaggle chia nhỏ dữ liệu review thành 5 file độc lập theo mã sản phẩm để tiện lưu trữ, nhưng thực tế có rất nhiều khách hàng (author_id) mua chéo và viết đánh giá cho các sản phẩm nằm ở các file khác nhau.
   - **Áp dụng cho đồ án**: Đồ án cần chú ý gộp toàn bộ 5 file review này lại thành một bảng duy nhất khi huấn luyện mô hình gợi ý cộng tác Collaborative Filtering (SVD). Nếu huấn luyện riêng lẻ từng file, mô hình sẽ không học được hành vi mua hàng chéo của khách hàng, dẫn đến thuật toán gợi ý hoạt động kém chính xác và không đưa ra được đề xuất đúng nhu cầu thực tế.

4. **Từ thiết kế phi chuẩn hóa (Denormalization) trong các file review**:
   - **Đúc kết**: Các file review của Sephora lặp lại thông tin tên sản phẩm, thương hiệu và giá bán trực tiếp ở từng dòng đánh giá.
   - **Áp dụng cho đồ án**: Đây là một thiết kế rất thực tế và đồ án sẽ giữ nguyên cấu trúc phi chuẩn hóa này khi lưu trữ bảng reviews vào cơ sở dữ liệu Supabase. Việc này giúp ứng dụng web hiển thị các đánh giá kèm thông tin sản phẩm cực nhanh mà không cần thực hiện các câu lệnh ghép bảng (JOIN) nặng nề trên cơ sở dữ liệu lớn hơn 1 triệu dòng, tối ưu hóa tốc độ tải trang (Page Load) của website đồ án.

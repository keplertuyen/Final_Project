# BeautyAI — API Contract (Đặc tả REST API)

> Tài liệu này liệt kê danh sách các endpoint REST API chính thức của ứng dụng BeautyAI, định nghĩa phương thức, tham số truyền vào và kiểu dữ liệu trả về.

## 1. Danh sách các API Endpoints

### 1.1. Products Routers (`/api/products`)

| Endpoint | Method | Tham số query | Mô tả |
|---|---|---|---|
| `/api/products` | GET | `query`, `category`, `brand`, `min_price`, `max_price`, `min_rating`, `skin_type`, `sort_by`, `page`, `per_page` | Tìm kiếm, lọc và phân trang danh sách sản phẩm. |
| `/api/products/categories` | GET | Không | Trả về danh sách tất cả danh mục chính (primary_category) trong DB. |
| `/api/products/brands` | GET | Không | Trả về danh sách tất cả các thương hiệu (brand_name) trong DB. |
| `/api/products/{product_id}` | GET | Đường dẫn: `product_id` | Lấy chi tiết thông tin của một sản phẩm cụ thể. |

---

### 1.2. Recommendations Routers (`/api/recommendations`)

| Endpoint | Method | Payload / Tham số query | Mô tả |
|---|---|---|---|
| `/api/recommendations/skinquiz` | POST | Body JSON: `{ skin_type, concerns: [], category, budget_max, top_k }` | Chạy bộ lọc 4 tầng gợi ý sản phẩm phù hợp nhất cho Skin Quiz. |
| `/api/recommendations/similar/{product_id}`| GET | Đường dẫn: `product_id`, Query: `top_k` | Gợi ý 10 sản phẩm tương đồng dựa trên thành phần và nhãn (Content-Based). |
| `/api/recommendations/user` | POST | Body JSON: `{ user_id, top_k }` | Gợi ý sản phẩm dựa trên hành vi mua hàng tương tự (SVD Collaborative Filtering). |
| `/api/recommendations/trending` | GET | Query: `top_k` | Lấy các sản phẩm có lượt yêu thích (loves_count) cao nhất sàn. |
| `/api/recommendations/featured` | GET | Query: `top_k` | Lấy các sản phẩm có điểm chất lượng (rating kết hợp reviews) cao nhất. |

---

### 1.3. Users Routers (`/api/users`)

| Endpoint | Method | Payload | Mô tả |
|---|---|---|---|
| `/api/users/register` | POST | Body JSON: `{ email, password, name, skin_type, gender }` | Đăng ký tài khoản người dùng mới. |
| `/api/users/login` | POST | Body JSON: `{ email, password }` | Đăng nhập tài khoản, trả về token và thông tin người dùng. |
| `/api/users/profile` | GET | Headers: `Authorization: Bearer <token>` | Lấy thông tin cá nhân của tài khoản đang đăng nhập. |
| `/api/users/profile` | PUT | Headers + Body JSON | Cập nhật thông tin cá nhân (loại da, tên, ảnh đại diện...). |

---

### 1.4. Reviews Routers (`/api/reviews`)

| Endpoint | Method | Tham số / Payload | Mô tả |
|---|---|---|---|
| `/api/reviews/product/{product_id}`| GET | Query: `page`, `per_page` | Lấy danh sách reviews của sản phẩm (PostgreSQL + local CSV). |
| `/api/reviews/product/{product_id}`| POST | Body JSON: `{ rating, review_title, review_text, skin_type, is_recommended }` | Đăng đánh giá mới cho sản phẩm (ghi vào Supabase). |

---

### 1.5. Cart & Wishlist Routers

| Endpoint | Method | Payload / Headers | Mô tả |
|---|---|---|---|
| `/api/cart` | GET | Headers | Lấy thông tin các sản phẩm trong giỏ hàng. |
| `/api/cart` | PUT | Body JSON: `[{ product_id, quantity }]` | Đồng bộ toàn bộ giỏ hàng của người dùng lên DB. |
| `/api/wishlist` | GET | Headers | Lấy danh sách `product_id` yêu thích của user. |
| `/api/wishlist/toggle` | POST | Body JSON: `{ product_id }` | Thêm hoặc xóa sản phẩm khỏi Wishlist. |

---

### 1.6. Consultation Routers (`/api/consultation`)

| Endpoint | Method | Payload | Mô tả |
|---|---|---|---|
| `/api/consultation/chat` | POST | Body JSON: `{ message, user_id, history: [] }` | Chatbot tư vấn chăm sóc da, phân tích thành phần sản phẩm sử dụng mô hình LLM. |

---

## 2. Quy ước chung của API

- **Định dạng dữ liệu**: Mọi API nhận và trả về dữ liệu kiểu JSON, mã hóa UTF-8.
- **Trạng thái HTTP chuẩn**:
  * `200 OK`: Request xử lý thành công.
  * `201 Created`: Tạo mới tài nguyên thành công.
  * `400 Bad Request`: Tham số đầu vào không hợp lệ.
  * `401 Unauthorized`: Thiếu token hoặc token hết hạn.
  * `404 Not Found`: Không tìm thấy sản phẩm, đánh giá hoặc user.
  * `500 Internal Server Error`: Lỗi logic backend hoặc kết nối DB lỗi.
- **Quy ước phân trang**: Các danh sách lớn (như products, reviews) luôn có cấu trúc phân trang trả về:
```json
{
  "total": 2420,
  "page": 1,
  "per_page": 20,
  "total_pages": 121,
  "products": [...]
}
```

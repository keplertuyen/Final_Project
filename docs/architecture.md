# BeautyAI — Kiến trúc hệ thống

> Tài liệu này mô tả chi tiết kiến trúc hệ thống của đồ án BeautyAI (Hệ thống gợi ý mỹ phẩm thông minh).

## 1. Sơ đồ tổng thể

```
         ┌────────────────────────────────────────────────────────┐
         │                    React (Frontend)                    │
         │           Cổng mặc định: http://localhost:5173         │
         └───────────────────────────┬────────────────────────────┘
                                     │
                                     │ HTTP REST API (CORS enabled)
                                     ▼
         ┌────────────────────────────────────────────────────────┐
         │                   FastAPI (Backend)                    │
         │           Cổng mặc định: http://localhost:8000         │
         └─────┬─────────────────────┬──────────────────────┬─────┘
               │                     │                      │
               ▼                     ▼                      ▼
  ┌────────────────────────┐  ┌──────────────┐  ┌───────────────────────┐
  │  Supabase Cloud (DB)   │  │ local db.json│  │   Dữ liệu Trong RAM   │
  │  - PostgreSQL Cloud    │  │ - Fallback   │  │  - products_cleaned   │
  │  - Lớp Transaction     │  │   offline    │  │  - SVD (Collaborative)│
  │  - users, orders, cart │  │   database   │  │  - TF-IDF (Content)   │
  └────────────────────────┘  └──────────────┘  └───────────────────────┘
```

## 2. Các thành phần chính

| Thành phần | Trách nhiệm chính |
|---|---|
| **Frontend (React)** | Xây dựng giao diện hiển thị danh sách sản phẩm, bộ lọc, trang giỏ hàng, trang lịch sử đơn hàng, giao diện thực hiện Skin Quiz và chatbot tư vấn thông minh. |
| **Backend (FastAPI)** | Tiếp nhận yêu cầu từ Frontend, định tuyến xử lý REST API, kết nối Cơ sở dữ liệu Supabase, điều phối logic của hệ thống gợi ý và mô hình AI. |
| **PostgreSQL (Supabase)** | Cơ sở dữ liệu quan hệ lưu trữ dữ liệu người dùng (`users`), giỏ hàng (`cart_items`), danh sách yêu thích (`wishlist_items`), đơn hàng (`orders`) và bài reviews mới. |
| **local db.json** | Cơ chế lưu trữ dự phòng ngoại tuyến, tự động kích hoạt khi kết nối Supabase Cloud bị lỗi hoặc không có internet để đảm bảo hệ thống vẫn chạy được demo. |
| **In-Memory DataFrame** | Đọc dữ liệu `products_cleaned.csv` trực tiếp vào RAM thành DataFrame của Pandas khi backend khởi động. Hỗ trợ query tức thời mà không cần round-trip lên cloud. |
| **AI Recommender Engine** | Quản lý việc huấn luyện và sử dụng các mô hình: SVD (gợi ý cộng tác), TF-IDF và Cosine Similarity (gợi ý tương đồng sản phẩm), và bộ lọc logic 4 tầng (Skin Quiz). |

## 3. Lựa chọn thiết kế & Ưu điểm thực tế

- **Hybrid Data Store (Kết hợp bộ nhớ và Cloud)**: 
  * Dữ liệu danh mục sản phẩm (8.494 dòng) có dung lượng khoảng 14MB, rất ít thay đổi. Nếu lưu trữ toàn bộ vào PostgreSQL trên Cloud và thực hiện query tìm kiếm hay lọc thuộc tính, độ trễ mạng sẽ khiến giao diện bị đơ giật. Bằng cách lưu trữ CSV sạch và load thẳng vào RAM làm Pandas DataFrame, backend có thể trả kết quả tìm kiếm và lọc dưới 50ms.
  * Dữ liệu người dùng, giỏ hàng và đơn hàng mang tính chất giao dịch (gợi nhớ trạng thái) và thay đổi liên tục, do đó được lưu trữ bảo mật trên Supabase PostgreSQL Cloud.
- **Model Serialization (Pickling)**: 
  * Các mô hình ML (SVD cho gợi ý cộng tác và ma trận TF-IDF cho gợi ý tương đồng) được huấn luyện từ tập dữ liệu thô và lưu trữ dưới dạng file `.pkl` trong thư mục `backend/models/saved/`. Khi server khởi động, các mô hình này được load trực tiếp vào bộ nhớ để thực hiện tính toán độ tương đồng ngay lập tức khi người dùng xem sản phẩm.

## 4. Luồng dữ liệu hệ thống gợi ý

### Luồng 1: Gợi ý qua Skin Quiz (Rule-Based)
1. Người dùng trả lời các câu hỏi về loại da, tình trạng da, danh mục sản phẩm quan tâm và ngân sách trên giao diện React.
2. React gửi câu trả lời qua API `POST /api/recommendations/quiz`.
3. Backend tiếp nhận, áp dụng logic lọc 4 tầng (lọc danh mục cấp 3 -> cộng điểm da -> cộng điểm tình trạng da -> lọc giá và sắp xếp).
4. Backend trả về danh sách sản phẩm đã được xếp hạng phù hợp nhất dạng JSON.
5. Giao diện React hiển thị danh sách sản phẩm đề xuất.

### Luồng 2: Gợi ý sản phẩm tương tự (Content-Based)
1. Người dùng bấm xem chi tiết sản phẩm A.
2. React gửi mã sản phẩm `product_id` qua API `GET /api/recommendations/similar/{product_id}`.
3. Backend sử dụng ma trận TF-IDF đã được load sẵn trong RAM, tính Cosine Similarity giữa sản phẩm A và toàn bộ các sản phẩm khác.
4. Trả về top 10 sản phẩm có độ tương đồng cao nhất về hoạt chất và đặc tính.
5. Giao diện React hiển thị dưới dạng carousel "Sản phẩm tương tự".

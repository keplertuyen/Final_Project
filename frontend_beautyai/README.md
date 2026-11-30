# BeautyAI — Standalone Frontend Export

Thư mục này chứa toàn bộ các trang giao diện người dùng của **BeautyAI** được trích xuất thành các file HTML/CSS/JS độc lập, có thể mở trực tiếp trong bất kỳ trình duyệt web nào (Chrome, Safari, Edge, Firefox) mà không cần cài đặt Node.js hay khởi chạy máy chủ backend.

---

## 1. Cách Mở & Xem Trang Trực Tiếp (Local Viewing)

### Cách 1: Mở trực tiếp bằng trình duyệt (Nhanh nhất)
Chỉ cần nhấp đúp (Double-click) vào tệp:
👉 `frontend_beautyai/index.html`

### Cách 2: Chạy máy chủ tĩnh cục bộ (Khuyên dùng)
Mở terminal tại thư mục này và gõ:
```bash
python3 -m http.server 3000
```
Sau đó mở trình duyệt truy cập: `http://localhost:3000`

---

## 2. Danh Mục 13 Trang HTML Hoàn Chỉnh

| Tên File | Chức Năng Chính |
|---|---|
| **`index.html`** | Trang chủ: Hero banner, danh mục nổi bật, sản phẩm tuyển chọn, slider sản phẩm thịnh hành. |
| **`products.html`** | Danh mục 8,494 sản phẩm: Smart Filter (Vegan, Cruelty-free, Niacinamide, BHA...), lọc giá, phân trang. |
| **`product-detail.html`** | Chi tiết sản phẩm: Tab INCI khoa học (Safety Score, Comedogenic), Biểu đồ công năng, Combo mua kèm (Apriori). |
| **`skin-quiz.html`** | Chẩn đoán da 4 tầng: 4 bước câu hỏi tương tác & Routine Builder Sáng/Tối kèm nút Chat-to-Cart. |
| **`ingredient-analyzer.html`** | Phân tích thành phần INCI: Nhận diện hoạt chất, cảnh báo kích ứng & bít tắc lỗ chân lông tức thì. |
| **`compare.html`** | Bảng so sánh trực quan sản phẩm side-by-side theo tiêu chí thành phần, giá bán và an toàn. |
| **`cart.html`** | Giỏ hàng: Cảnh báo Xung đột hoạt chất (Smart Conflict Detector), áp dụng Voucher đa tầng. |
| **`checkout.html`** | Thanh toán đơn hàng: Địa chỉ nhận hàng, phương thức COD & Cổng thanh toán VNPay Sandbox. |
| **`wishlist.html`** | Danh sách sản phẩm yêu thích đã thả tim, chuyển nhanh vào giỏ hàng. |
| **`profile.html`** | Quản lý tài khoản: Thẻ Digital Skin ID, Danh sách đen dị ứng (Allergy Blacklist) & Lịch sử đơn hàng. |
| **`expert-consult.html`** | Trợ lý ảo da liễu Lumi: Khung chat AI thông minh, tư vấn giải đáp y khoa & thêm combo vào giỏ. |
| **`support.html`** | Trung tâm hỗ trợ: 4 nhóm chính sách và FAQ giải đáp câu hỏi thường gặp dạng accordion. |
| **`admin.html`** | Bảng điều khiển quản trị: Thống kê doanh thu, biểu đồ phân bổ danh mục & cấu hình tỷ giá USD/VND. |

---

## 3. Các Tính Năng Tương Tác Có Sẵn Trên File HTML

- **Chuyển đổi Tiền Tệ Tức Thời (VND ↔ USD):** Bấm nút `₫ VND` hoặc `$ USD` trên thanh điều hướng Navbar để cập nhật lại toàn bộ giá trên màn hình theo tỷ giá `1 USD = 25.400 VND`.
- **Ngăn Kéo Giỏ Hàng (Cart Drawer):** Bấm vào biểu tượng giỏ hàng 🛍️ để mở drawer trượt mượt mà từ cạnh phải màn hình.
- **Cửa Sổ Đăng Nhập / Đăng Ký (Auth Modal):** Bấm vào biểu tượng tài khoản 👤 để mở modal pop-up.
- **Chuyển Tab Chuyên Sâu (Tabs Switching):** Hoạt động mượt mà trên trang Chi tiết sản phẩm (INCI / Đánh giá / Hướng dẫn dùng) và Skin Quiz.

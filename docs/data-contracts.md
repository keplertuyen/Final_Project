# BeautyAI — Data Contracts (Mô hình dữ liệu & cấu trúc bảng)

> **Cập nhật lần cuối:** 2026-09-14
> Tài liệu mô tả toàn bộ cấu trúc dữ liệu của hệ thống theo kiến trúc **Hybrid Storage**:
> - **PostgreSQL (Supabase):** Dữ liệu giao dịch & tài khoản người dùng
> - **CSV / RAM (Pandas DataFrame):** Dữ liệu sản phẩm & lịch sử đánh giá Sephora

---

## 1. PostgreSQL — Supabase (Dữ liệu người dùng & giao dịch)

> **Connection:** `ap-southeast-1` (Singapore) · Compute: NANO · Free tier  
> **Source of truth:** `backend/db_sql.py`

### Sơ đồ quan hệ

```
users (id PK)
 ├──< cart_items     (user_id FK → CASCADE DELETE)
 ├──< wishlist_items (user_id FK → CASCADE DELETE)
 └──< orders         (user_id FK → SET NULL)
```

---

### Bảng 1: `users`

**Mô tả:** Tài khoản và thông tin cá nhân của người dùng BeautyAI.

| Cột | Kiểu | Ràng buộc | Mô tả |
|-----|------|-----------|-------|
| `id` | String | **PK** | UUID hoặc string định danh duy nhất |
| `name` | String(100) | NOT NULL | Họ và tên đầy đủ |
| `email` | String(255) | NOT NULL · UNIQUE · **INDEX** | Email đăng nhập |
| `password_hash` | String | NOT NULL | Mật khẩu đã mã hóa (bcrypt) |
| `role` | String(20) | Default: "user" | `user` hoặc `admin` |
| `gender` | String(20) | | Giới tính |
| `skin_type` | String(50) | | Loại da: `oily`, `dry`, `combination`, `normal` |
| `avatar_url` | String(500) | | URL ảnh đại diện |
| `created_at` | DateTime | Default: now() | Thời điểm đăng ký |

**Constraints:**
- `CHECK ck_users_role`: `role IN ('user', 'admin')`
- `INDEX ix_users_email`: tối ưu login query

---

### Bảng 2: `cart_items`

**Mô tả:** Giỏ hàng tạm thời của người dùng. Sản phẩm được tra cứu từ RAM theo `product_id`.

| Cột | Kiểu | Ràng buộc | Mô tả |
|-----|------|-----------|-------|
| `id` | Integer | **PK** · Autoincrement | Mã dòng tự tăng |
| `user_id` | String | **FK** → `users.id` · NOT NULL | Chủ giỏ hàng |
| `product_id` | String(100) | NOT NULL | Mã sản phẩm (ref tới CSV/RAM) |
| `quantity` | Integer | Default: 1 | Số lượng |

**Constraints:**
- `FK fk_cart_user_id`: `ON DELETE CASCADE` — xóa user → xóa giỏ hàng
- `CHECK ck_cart_qty`: `quantity > 0`
- `INDEX ix_cart_items_user_id`: tối ưu load giỏ hàng
- `INDEX ix_cart_product_id`: tối ưu filter theo sản phẩm

---

### Bảng 3: `wishlist_items`

**Mô tả:** Danh sách sản phẩm yêu thích. Sản phẩm được tra cứu từ RAM theo `product_id`.

| Cột | Kiểu | Ràng buộc | Mô tả |
|-----|------|-----------|-------|
| `id` | Integer | **PK** · Autoincrement | Mã dòng tự tăng |
| `user_id` | String | **FK** → `users.id` · NOT NULL | Chủ wishlist |
| `product_id` | String(100) | NOT NULL | Mã sản phẩm (ref tới CSV/RAM) |

**Constraints:**
- `FK fk_wishlist_user_id`: `ON DELETE CASCADE` — xóa user → xóa wishlist
- `INDEX ix_wishlist_items_user_id`: tối ưu load wishlist
- `INDEX ix_wishlist_product_id`: tối ưu filter theo sản phẩm

---

### Bảng 4: `orders`

**Mô tả:** Lịch sử đơn hàng đã đặt. Giữ lại kể cả khi user bị xóa (SET NULL).

| Cột | Kiểu | Ràng buộc | Mô tả |
|-----|------|-----------|-------|
| `order_id` | String | **PK** | Mã đơn hàng (ví dụ: `ORDER-A1B2`) |
| `user_id` | String | **FK** → `users.id` · Nullable | Người đặt hàng |
| `items_json` | Text | NOT NULL | JSON: `[{product_id, name, qty, price}]` |
| `total` | Float | NOT NULL | Tổng giá trị đơn hàng (USD) |
| `status` | String(30) | Default: "confirmed" | Trạng thái đơn hàng |
| `created_at` | DateTime | Default: now() | Thời điểm đặt hàng |

**Constraints:**
- `FK fk_orders_user_id`: `ON DELETE SET NULL` — xóa user vẫn giữ đơn hàng
- `CHECK ck_orders_total`: `total >= 0`
- `CHECK ck_orders_status`: `status IN ('pending','confirmed','shipped','delivered','cancelled')`
- `INDEX ix_orders_user_id`: tối ưu lịch sử đơn hàng của user
- `INDEX ix_orders_created_at`: tối ưu sắp xếp theo ngày

---

## 2. CSV / RAM — Dữ liệu sản phẩm & đánh giá Sephora

> Được load vào **Pandas DataFrame** khi backend khởi động.
> Không lưu trong Supabase để tránh vượt quota (500MB free tier) và đảm bảo query sub-millisecond.

### File 1: `data/cleaned/products_cleaned.csv`

**Kích thước:** 8,494 sản phẩm · 34 cột · ~8MB

| Cột quan trọng | Mô tả |
|----------------|-------|
| `product_id` | Khóa chính (ví dụ: `P473671`) |
| `product_name`, `brand_name` | Tên sản phẩm & thương hiệu |
| `price_usd` | Giá bán (USD) |
| `rating` | Điểm đánh giá Bayesian Average (1–5) |
| `loves_count`, `reviews` | Lượt yêu thích & đánh giá trên Sephora |
| `primary_category` | Danh mục cấp 1 (Skincare, Makeup, ...) |
| `secondary_category` | Danh mục cấp 2 |
| `tertiary_category` | Danh mục cấp 3 |
| `highlights` | Tags đặc trưng (Vegan, Best for Oily Skin, ...) |
| `ingredients` | Thành phần đã chuẩn hóa (dùng TF-IDF) |
| `price_range` | Nhóm giá: Budget / Mid / Premium / Luxury |

---

### File 2: `data/cleaned/reviews_user_2plus.csv`

**Kích thước:** 801,416 đánh giá (users có ≥ 2 reviews) · dùng cho ML training

| Cột quan trọng | Mô tả |
|----------------|-------|
| `author_id` | ID người đánh giá |
| `product_id` | Mã sản phẩm |
| `rating` | Điểm đánh giá (1–5 sao) |

---

### File 3: `data/cleaned/apriori_rules.csv`

**Kích thước:** 15,258 association rules

| Cột | Mô tả |
|-----|-------|
| `antecedent` | Sản phẩm nguồn (product_id) |
| `consequent` | Sản phẩm gợi ý (product_id) |
| `support` | Tần suất xuất hiện cùng nhau |
| `confidence` | Xác suất mua consequent khi đã mua antecedent |
| `lift` | Độ mạnh của rule (avg: 66.71, max: 2,680.83) |

---

## 3. Tóm tắt Chiến lược Lưu trữ

| Loại dữ liệu | Nơi lưu | Lý do |
|-------------|---------|-------|
| Tài khoản, giỏ hàng, đơn hàng | **Supabase PostgreSQL** | Cần persistence, ACID, quan hệ |
| 8,494 sản phẩm Sephora | **RAM (Pandas DataFrame)** | Sub-millisecond query, không đổi |
| 800K+ reviews lịch sử | **RAM (Pandas DataFrame)** | Chỉ dùng lúc train ML, quá lớn cho free tier |
| 15,258 Apriori rules | **CSV + RAM** | Load lúc khởi động, dùng cho "Bought Together" |

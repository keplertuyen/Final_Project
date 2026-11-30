# CHANGE-002: Tích hợp PRD Lumière vào BeautyAI — Kiến trúc lai .NET + FastAPI, song tệ VND/USD

> **Syntheprise Framework Change Spec**  
> **Status:** Proposal  
> **Author:** AI Agent (Antigravity) — chờ Human Engineer duyệt  
> **Date:** 2026-10-20  
> **Nguồn yêu cầu:** File PRD `.docx` ở thư mục gốc + quyết định của chủ dự án ngày 2026-10-20

---

## 0. Quyết định đã chốt

| Hạng mục | Quyết định | Ghi chú |
|---|---|---|
| Backend | **Giữ FastAPI + thêm .NET** | Cách hiểu đề xuất: .NET 8 làm lõi thương mại điện tử, FastAPI giữ vai trò AI/ML service (xem mục 3.1) |
| Frontend | Giữ React 18 + Vite | Không chuyển Next.js / Tailwind |
| Nhận diện | Giữ tên "BeautyAI" + tông nâu hiện tại | Không áp dụng bảng màu Indigo/Rose/Sage của PRD |
| Chatbot | **Chưa chốt** | Thiết kế dạng plug-in: mặc định rule-based, có thể bật LLM sau mà không sửa frontend |
| Tiền tệ | **Cả VND và USD** | USD là giá gốc dữ liệu, VND quy đổi theo tỷ giá cấu hình |

---

## 1. Problem Statement & Motivation

- PRD Lumière bổ sung nhiều tính năng giá trị (Smart Filter thành phần, tab INCI, Digital Skin ID, cảnh báo xung đột hoạt chất, Routine Builder, Chat-to-Cart, voucher đa tầng, thanh toán VNPay) nhưng đề xuất stack không khớp dự án.
- Rubric chấm điểm viết theo .NET (Stored Procedure, Dapper, DataAnnotation, Clean Architecture). Repo đã có khung `backend-dotnet/` (.NET 8, 4 project: Domain, Application, Infrastructure, WebAPI) nhưng mới là template.
- Toàn bộ mô hình ML (TF-IDF, SVD, Apriori) và Skin Quiz đang viết bằng Python, chuyển sang C# là tốn công và không cần thiết.

---

## 2. Requirements Delta

### 2.1. FR thêm mới (lấy từ PRD, đã lọc theo khả năng của dữ liệu Sephora)

| Mã | Yêu cầu | Nguồn dữ liệu |
|---|---|---|
| FR-04.1 | Smart Filter: lọc chứng nhận (Vegan, Cruelty-Free, Clean) | Cột `highlights` |
| FR-04.2 | Smart Filter: lọc loại trừ (Fragrance/Paraben/Alcohol/Mineral-oil free) | `highlights` + quét ngược `ingredients` |
| FR-04.3 | Smart Filter: lọc hoạt chất (Niacinamide, BHA, AHA, Retinol, HA, Centella, Vitamin C) | Quét `ingredients` |
| FR-05.1 | PDP tab INCI: Safety Score nội bộ (thay EWG), Comedogenic 0–5, công năng từng chất | Từ điển `ingredients` tự xây |
| FR-05.2 | PDP biểu đồ tỷ lệ công năng (Dưỡng ẩm, Làm dịu, Chống oxy hóa, Đặc trị) | Từ điển + `recharts` |
| FR-05.3 | Review hiển thị nhãn loại da người viết | Cột `skin_type` có sẵn trong reviews |
| FR-06.1 | Digital Skin ID: loại da, vấn đề da, Allergy Blacklist | Bảng mới `skin_profiles` |
| FR-06.2 | Cảnh báo đỏ khi xem sản phẩm chứa chất trong Blacklist | So khớp `product_ingredients` |
| FR-07.1 | Conflict Detector cho giỏ hàng / routine (BHA+Retinol, AHA+Vitamin C...) | Bảng luật cứng |
| FR-07.2 | Routine Builder Sáng/Tối từ Skin Quiz | Mở rộng quiz 4 tầng, gán vai trò theo `tertiary_category` |
| FR-07.3 | Chat-to-Cart: nút "thêm cả routine vào giỏ" | Endpoint thêm nhiều sản phẩm |
| FR-08.1 | Voucher đa tầng (Brand + Sàn + Freeship) | Bảng mới `vouchers` |
| FR-08.2 | Thanh toán COD + VNPay sandbox | VNPay yêu cầu số tiền VND |
| FR-09.1 | Hiển thị giá song song / chuyển đổi VND ↔ USD | Xem mục 3.4 |

### 2.2. FR ngoài phạm vi đợt này (ghi nhận, làm sau nếu còn thời gian)

- OCR quét nhãn hộp (độ chính xác thấp).
- Từ điển 30.000+ INCI và điểm EWG chính thức (không có nguồn hợp lệ).
- LLM + RAG (chờ quyết định chatbot).
- Tích điểm hội viên, Affiliate KOC.

### 2.3. NFR Delta

- NFR-05: API thương mại (.NET) phản hồi danh sách sản phẩm dưới 300ms với 8.494 bản ghi (có index).
- NFR-06: Các API AI (FastAPI) giữ dưới 300ms trừ chatbot LLM (nếu bật).
- NFR-07: Mọi số tiền lưu kèm `currency` và `exchange_rate` tại thời điểm đặt hàng để truy vết.

---

## 3. Proposed Design & Changes

### 3.1. Kiến trúc lai

```text
                   React 18 + Vite (localhost:5173)
                               │  (chỉ gọi 1 base URL)
                               ▼
         ┌──────────────────────────────────────────────┐
         │  .NET 8 WebAPI — LÕI THƯƠNG MẠI (localhost:5000)│
         │  Clean Architecture: Domain / Application /   │
         │  Infrastructure / WebAPI                      │
         │  Auth JWT · Catalog · Filter · Cart · Order   │
         │  Voucher · Payment · Skin ID · Admin · Excel  │
         │  EF Core (CRUD) + Dapper (Stored Procedure)   │
         └───────┬───────────────────────────┬──────────┘
                 │ EF Core / Npgsql          │ HttpClient (proxy /api/ai/*)
                 ▼                           ▼
   ┌──────────────────────────┐   ┌──────────────────────────────┐
   │ PostgreSQL (Supabase)    │   │ FastAPI — AI SERVICE (:8000) │
   │ users, products, orders, │   │ Skin Quiz 4 tầng, TF-IDF,    │
   │ ingredients, vouchers... │   │ SVD, Apriori, Ingredient     │
   └──────────────────────────┘   │ Analyzer, Conflict, Routine, │
                                  │ Chat (plug-in provider)      │
                                  │ Đọc data/processed/ vào RAM  │
                                  └──────────────────────────────┘
```

- **Frontend chỉ gọi .NET.** .NET chuyển tiếp các route `/api/ai/*` sang FastAPI → một chỗ xác thực JWT, một API contract, đúng tinh thần "API Gateway / BFF".
- **FastAPI không còn quản lý user, cart, order.** Các router `users`, `cart`, `wishlist`, `admin` của Python bị khai tử dần sau khi .NET thay thế (giữ lại tới khi frontend chuyển xong để không gãy demo).

### 3.2. Thay đổi Invariant (cần sửa `AGENTS.md`, `core-principles.md`)

| Invariant | Hiện tại | Sau thay đổi |
|---|---|---|
| 4 — Hybrid Storage | Sản phẩm chỉ nằm trong RAM DataFrame | **Sản phẩm có bản chính trong PostgreSQL** (cho CRUD, filter, stored procedure của .NET). FastAPI vẫn nạp `data/processed/products_ready.csv` vào RAM cho ML. Reviews lịch sử 1,1 triệu dòng vẫn chỉ ở CSV/RAM |
| 5 — API Contract | `docs/api-contract.md` mô tả FastAPI | Tách 2 phần: Commerce API (.NET) và AI API (FastAPI nội bộ) |
| Khóa sản phẩm | `product_id` dạng `P473671` | **Giữ nguyên** (không đổi sang UUID như PRD) để không phá mô hình ML |

> [!NOTE]
> Khi admin sửa sản phẩm trên .NET, dữ liệu ML trong RAM của FastAPI sẽ lệch. Giải pháp: endpoint admin "Đồng bộ dữ liệu AI" xuất lại `products_ready.csv` từ PostgreSQL rồi gọi FastAPI nạp lại.

### 3.3. Database Schema mới (PostgreSQL, quản lý bằng EF Core Migrations)

| # | Bảng | Ghi chú |
|---|---|---|
| 1 | `users` | Giữ cấu trúc cũ, thêm `phone` |
| 2 | `brands` | Tách từ `brand_id`, `brand_name` |
| 3 | `categories` | Cây 3 cấp `primary` → `secondary` → `tertiary` (`parent_id`) |
| 4 | `products` | PK `product_id` VARCHAR, `price_usd`, cờ `is_vegan`, `is_cruelty_free`, `is_fragrance_free`, `is_paraben_free`, `is_alcohol_free`, `stock_quantity` (giả lập), `slug` |
| 5 | `ingredients` | Từ điển nội bộ: `inci_name`, `vietnamese_name`, `safety_score` 1–10, `comedogenic_rating` 0–5, `functions` JSONB, `irritation_risk` |
| 6 | `product_ingredients` | `product_id`, `ingredient_id`, `ingredient_order`, `is_key_active` |
| 7 | `skin_profiles` | `user_id` PK/FK, `skin_type`, `skin_concerns` |
| 8 | `skin_profile_allergies` | Bảng nối thay cho mảng UUID của PRD (có FK thật) |
| 9 | `cart_items` | Giữ cũ |
| 10 | `wishlist_items` | Giữ cũ |
| 11 | `orders` | Thêm `currency`, `exchange_rate`, `subtotal_usd`, `discount`, `total_usd`, `total_vnd`, `payment_method`, `payment_status`, `shipping_address` |
| 12 | `order_items` | Thay cho cột `items_json` (chuẩn hóa) |
| 13 | `vouchers` | `code`, `type` (brand/platform/freeship), `value`, `min_order`, `valid_from`, `valid_to` |
| 14 | `order_vouchers` | Nối đơn hàng – voucher (cho phép xếp chồng) |
| 15 | `reviews` | Review mới của người dùng (review Sephora lịch sử vẫn ở CSV) |
| 16 | `chat_sessions`, `chat_messages` | Log hội thoại, dùng cho mọi provider chatbot |
| 17 | `app_settings` | Lưu `usd_vnd_rate` và cấu hình động |

**Stored Procedures / Functions (đáp ứng rubric Credit):** `sp_revenue_by_period`, `sp_top_selling_products`, `sp_filter_products` (gọi bằng Dapper).

### 3.4. Thiết kế song tệ VND / USD

- **Nguồn gốc:** `products.price_usd` (giá Sephora) là giá chuẩn duy nhất được lưu.
- **Quy đổi:** `price_vnd = round(price_usd × usd_vnd_rate, -3)` (làm tròn tới 1.000đ). Tỷ giá lưu trong `app_settings`, admin chỉnh được.
- **Frontend:** `AppContext` thêm `currency` ("VND" | "USD"), lưu `localStorage`, nút chuyển trên Navbar cạnh nút ngôn ngữ; hàm dùng chung `formatPrice(usd)`.
- **Đơn hàng:** chụp lại `exchange_rate` tại thời điểm đặt; lưu cả `total_usd` và `total_vnd`. VNPay luôn gửi `total_vnd`; COD hiển thị theo đồng khách chọn.

### 3.5. Chatbot dạng plug-in (vì chưa chốt)

- FastAPI định nghĩa interface `ChatProvider` với 2 lớp: `RuleBasedProvider` (mặc định, logic hiện có) và `LLMProvider` (bật bằng biến môi trường `CHAT_PROVIDER=llm` + API key).
- **Cả hai trả cùng một JSON schema** (theo mục 7 của PRD): `message`, `skin_type_detected`, `warnings[]`, `recommended_products[{product_id, role, match_rate}]`.
- Frontend chỉ render theo schema → đổi provider không cần sửa giao diện. Nút Chat-to-Cart hoạt động với cả hai.

### 3.6. Data pipeline (giữ đúng 3 tầng)

- `scripts/transform_data.py` bổ sung ở Tầng 3: các cột cờ chứng nhận/hoạt chất, `slug`, `stock_quantity` giả lập (seed cố định 42, ghi rõ trong báo cáo là dữ liệu mô phỏng).
- Script mới `scripts/build_ingredient_dictionary.py`: tách INCI từ 8.494 sản phẩm → `data/processed/ingredients.csv` và `product_ingredients.csv`; gắn Safety Score / Comedogenic từ bảng tra công khai cho vài trăm chất phổ biến.
- Script mới `scripts/seed_postgres.py` (hoặc EF Core seeder): nạp Tầng 3 vào PostgreSQL.
- Tầng 1 và Tầng 2 **không bị động tới**.

### 3.7. File / thư mục bị ảnh hưởng

| Khu vực | Thay đổi |
|---|---|
| `backend-dotnet/` | Viết mới toàn bộ: entity, DbContext, migrations, controllers, JWT, Dapper, proxy AI |
| `backend/` | Tái tổ chức thành AI service; thêm `conflict_detector`, `routine_builder`, `chat_providers`; giữ router cũ tạm thời |
| `frontend/src/services/api.js` | Đổi base URL sang .NET; gom route AI về `/api/ai/*` |
| `frontend/src/context/AppContext.jsx` | Thêm `currency`, `skinProfile` |
| `frontend/src/pages/` | `Products.jsx` (Smart Filter), `ProductDetail.jsx` (tab INCI, cảnh báo đỏ), `Profile.jsx` (Skin ID), `Cart.jsx`/`Checkout.jsx` (voucher, VNPay, conflict), `SkinQuiz.jsx` (routine), `ExpertConsult.jsx` (Chat-to-Cart) |
| `docs/` | `api-contract.md`, `data-contracts.md`, `architecture.md`, `roadmap.md` |
| Gốc | `AGENTS.md`, `core-principles.md`, `requirements.md`, `beauty-ai-planner-prompt.md` |

---

## 4. Lộ trình thực hiện đề xuất

| Giai đoạn | Nội dung | Kết quả nghiệm thu |
|---|---|---|
| **A — Tài liệu & dữ liệu** | Cập nhật docs, mở rộng `transform_data.py`, xây từ điển INCI | `doctor.py` PASS; `data/processed/` có thêm `ingredients.csv`, `product_ingredients.csv` |
| **B — Lõi .NET** | Entity, EF Core migrations, seed, Auth JWT, Catalog + Smart Filter, Cart, Order | Swagger chạy; filter trả đúng số lượng như bảng kiểm tra dữ liệu |
| **C — AI service + proxy** | Conflict Detector, Routine Builder, chat plug-in, proxy `/api/ai/*` | Gọi qua .NET nhận đúng JSON schema |
| **D — Frontend** | Chuyển API, song tệ, Smart Filter, tab INCI, Skin ID, routine, Chat-to-Cart | Full flow chạy trên trình duyệt |
| **E — Thanh toán & quản trị** | Voucher đa tầng, VNPay sandbox, Stored Procedure thống kê, Excel, QR đơn hàng | Thanh toán sandbox thành công; báo cáo doanh thu theo quý |
| **F — Tùy chọn** | LLM provider + RAG (pgvector), OCR | Chỉ khi đã chốt chatbot |

---

## 5. Test & Verification Plan

- `python scripts/doctor.py --quality-gate` sau mỗi giai đoạn.
- `dotnet build` + `dotnet test` (xUnit) cho Application layer: tính giá VND, áp voucher xếp chồng, kiểm tra tồn kho.
- Pytest cho AI service: Quiz 4 tầng giữ nguyên kết quả cũ (regression), Conflict Detector với các cặp hoạt chất đã biết.
- Kiểm tra số liệu filter khớp thống kê dữ liệu ngày 2026-10-20: Vegan 2.623, Cruelty-Free 1.775, Without Parabens 1.414, Niacinamide 516, Salicylic Acid 402, Retinol 106.
- Kiểm tra song tệ: 1 đơn hàng lưu đủ `exchange_rate`, `total_usd`, `total_vnd`; đổi tỷ giá sau đó không làm thay đổi đơn cũ.

---

## 6. Câu hỏi còn mở

1. **Xác nhận cách hiểu backend:** .NET làm lõi thương mại + FastAPI làm AI service (như mục 3.1), đúng ý bạn chưa?
2. **Tỷ giá mặc định:** đề xuất `1 USD = 25.400 VND` (admin chỉnh được). Đồng ý không?
3. **Đồng tiền mặc định khi mở web:** VND hay USD?
4. **Frontend gọi API:** chỉ qua .NET (khuyến nghị) hay gọi thẳng cả 2 backend?

---

## 7. Review & Sign-off

- [ ] Human Engineer Review
- [ ] Trả lời 4 câu hỏi ở mục 6
- [ ] Quality Gate Verification (`python scripts/doctor.py --quality-gate`)

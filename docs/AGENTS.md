# AGENTS.md — Hiến pháp dự án BeautyAI

> File này là LUẬT TỐI CAO cho mọi AI Agent (Antigravity, Claude Code, Gemini...) làm việc trong repo.
> Mọi quyết định kiến trúc, đặt tên, công nghệ đã được thống nhất — KHÔNG tự ý thay đổi.
> Khi mâu thuẫn giữa suy luận của Agent và tài liệu trong `docs/`, tài liệu trong `docs/` thắng.

## 1. Tóm tắt dự án

- **Sản phẩm:** BeautyAI — Hệ thống thương mại điện tử mỹ phẩm thông minh kết hợp AI Recommendation (Gợi ý sản phẩm cá nhân hóa và tư vấn chatbot) cho người dùng cuối.
- **Dữ liệu:** Sephora Products & Skincare Reviews (Kaggle) với 8.494 sản phẩm và hơn 1,1 triệu lượt đánh giá.
- **Stack công nghệ chính:** ReactJS + TypeScript + Vite (Frontend) · Python 3.11+ FastAPI (Backend) · PostgreSQL on Supabase Cloud + db.json (local fallback) · scikit-learn (TF-IDF Content-Based) · Surprise (SVD Collaborative Filtering) · Custom Python Quiz engine.
- **Ngôn ngữ UI mặc định:** Tiếng Anh.

## 2. Luật bất biến (KHÔNG ĐƯỢC VI PHẠM)

1. **Không sử dụng nháy đơn `abc` (dạng nháy đơn)** trong bất kỳ giải thích, nhận xét, hoặc báo cáo markdown (`.md`) nào trong dự án. Tất cả chuỗi và nhãn phải sử dụng nháy kép `"abc"` hoặc dấu backtick.
2. **Quy trình làm sạch dữ liệu (Data Cleaning):** Phải tuân thủ nghiêm ngặt 6 bước làm sạch sản phẩm và reviews trong `backend/clean_data.py`. Không bỏ qua bước điền khuyết tự động.
3. **Logic thuật toán gợi ý Quiz (4 tầng):**
   - Tầng 1: Lọc đúng loại sản phẩm theo `tertiary_category`.
   - Tầng 2: Chấm điểm loại da từ `highlights` (+3 điểm).
   - Tầng 3: Chấm điểm tình trạng da từ `highlights` (+2 điểm/concern).
   - Tầng 4: Lọc khoảng giá `price_range` và sắp xếp theo điểm -> rating -> loves.
4. **Phân vai lưu trữ database:**
   - **Supabase Cloud (PostgreSQL)**: Lưu thông tin giao dịch, tài khoản người dùng (`users`), giỏ hàng (`cart_items`), danh sách yêu thích (`wishlist_items`), đơn hàng (`orders`), và các bài reviews mới do người dùng viết.
   - **In-RAM DataFrame**: Đọc toàn bộ 8.494 sản phẩm từ `products_cleaned.csv` vào RAM khi khởi động backend để đảm bảo API query phản hồi nhanh chóng mà không gây quá tải cho PostgreSQL Cloud.
   - **db.json**: Dùng làm cơ chế fallback local dự phòng khi mất kết nối Supabase Cloud.
5. **Định dạng thời gian:** Lưu trữ ở dạng UTC ISO-8601; hiển thị quy đổi sang múi giờ `Asia/Ho_Chi_Minh` ở giao diện UI.
6. **Không tự ý thêm thư viện lớn** bên ngoài requirements mà chưa được duyệt.

## 3. Cấu trúc thư mục monorepo (cố định)

```
Final_Project/
├─ frontend/                # React (Vite) — TypeScript
│  ├─ src/
│  │  ├─ components/        # UI Components
│  │  ├─ pages/             # Màn hình chính (Products, Quiz, Chatbot, Cart, Profile...)
│  │  └─ App.tsx
│  ├─ index.html
│  └─ package.json
├─ backend/                 # Python FastAPI
│  ├─ data/                 # Dữ liệu CSV sạch và các model AI (.pkl) đã train
│  ├─ models/               # logic ML/DL, TF-IDF, SVD và model_manager
│  ├─ routers/              # router REST API (products, users, cart, wishlist, admin...)
│  ├─ clean_data.py         # Pipeline làm sạch dữ liệu thô
│  ├─ train_models.py       # Huấn luyện model TF-IDF và SVD
│  ├─ migrate_data.py       # Import dữ liệu sạch lên Supabase
│  ├─ database.py           # Kết nối SQLAlchemy (PostgreSQL Cloud)
│  └─ main.py               # Điểm khởi động FastAPI application
├─ docs/                    # Nguồn sự thật (Chứa hiến pháp, kiến trúc, contracts và báo cáo)
│  ├─ AGENTS.md             # Hiến pháp - Luật tối cao cho mọi Agent
│  ├─ architecture.md       # Thiết kế kiến trúc Front-to-Back
│  ├─ data-contracts.md     # Đặc tả database & mô hình dữ liệu
│  ├─ api-contract.md       # Danh sách REST API endpoints
│  ├─ design-tokens.md      # Quy chuẩn giao diện UI/UX
│  ├─ CSV.md                # Cấu trúc file CSV & Phân tích null/clean
│  └─ Analysis + Recommendation.md # Phân tích EDA & thuật toán gợi ý
```

## 4. Bản đồ ngữ cảnh — đọc đúng file cho đúng việc

| Khi làm việc về... | BẮT BUỘC đọc |
|---|---|
| Hiến pháp dự án, luật bất biến | `docs/AGENTS.md` |
| Kiến trúc tổng thể, storage, luồng dữ liệu | `docs/architecture.md` |
| Schema bảng, quan hệ, payload dữ liệu | `docs/data-contracts.md` |
| Endpoint REST API, quy ước response/lỗi | `docs/api-contract.md` |
| UI/UX, design tokens, component UI | `docs/design-tokens.md` |
| Phân tích dữ liệu & các bước làm sạch | `docs/CSV.md` |
| Thuật toán & hệ thống Gợi ý (Quiz, SVD, TF-IDF) | `docs/Analysis + Recommendation.md` |

## 5. Quy ước code

**Python (backend):**
- Sử dụng Python 3.11+; khai báo dependency trong `requirements.txt`.
- Type hints khuyến khích cho các hàm API; Pydantic v2 cho schema dữ liệu.
- Đặt tên: `snake_case` cho hàm/biến, `PascalCase` cho class. Bảng DB: `snake_case` số nhiều.
- Secrets chỉ nằm trong `.env` — không commit, không log.

**TypeScript (frontend):**
- Cấu hình TypeScript strict; ESLint + Prettier.
- Component viết dưới dạng Functional Components (`PascalCase`), hooks (`useCamelCase`).

## 6. Định nghĩa hoàn thành (Definition of Done)

1. Code chạy không lỗi, API trả về dữ liệu chuẩn JSON.
2. Không vi phạm luật bất biến (đặc biệt là quy tắc nháy đơn trong tài liệu markdown).
3. Đã test hoạt động của bộ gợi ý Quiz (lọc đúng danh mục, điểm số loại da và giá tiền).
4. Đã xuất Artifact (plan/walkthrough) để người dùng review trước khi kết thúc task.

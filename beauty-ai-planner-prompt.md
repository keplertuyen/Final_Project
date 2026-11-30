# PLANNER PROMPT — Dự án "BeautyAI"

> **Bản đặc tả kiến trúc & quy hoạch hệ thống chính thức cho BeautyAI**  
> Dán toàn bộ tài liệu này vào AI Coding Agent (Claude, Cursor, Antigravity, Copilot...) làm system/kickoff prompt.  
> Tài liệu phân tách độc lập các module: **Frontend**, **Backend**, **MCP**, **Data**, **Train Model**, và **Hệ thống AI Agent Governance (AGENTS.md)**.  
> **Cập nhật lần cuối:** 2026-09-18

---

## 1. Bối cảnh & Mục tiêu Tổng thể

Xây dựng **BeautyAI** — nền tảng thương mại điện tử chuyên về mỹ phẩm và chăm sóc da cá nhân hóa, tích hợp:
1. **Hệ thống gợi ý đa mô hình (Multi-Engine Recommendation):**
   - Skin Quiz 4 tầng (Rule-Based Deterministic Scoring)
   - Gợi ý tương đồng sản phẩm (Content-Based TF-IDF + Cosine Similarity)
   - Gợi ý theo hành vi người dùng tương đồng (Collaborative Filtering SVD)
   - Gợi ý combo thường mua kèm (Apriori Association Rule Mining)
2. **AI Consultation & Ingredient Safety Analyzer:**
   - Phân tích độ an toàn thành phần mỹ phẩm (comedogenic rating, irritants, an toàn cho mẹ bầu)
   - Trợ lý tư vấn chăm sóc da tự động (rule-based + knowledge matching, chạy hoàn toàn nội bộ)
3. **Dữ liệu thực tế từ Sephora:**
   - 8,494 sản phẩm chính hãng thuộc 9 danh mục lớn
   - Hơn 1.1 triệu đánh giá người dùng thực tế đã qua làm sạch và khai phá dữ liệu

---

## 2. Kiến trúc Phân vùng Thư mục (Monorepo Architecture)

Dự án được phân tách thành 6 phân hệ cốt lõi, đảm bảo tính đóng gói, dễ tái sử dụng và mở rộng:

```text
Final_Project/
├── AGENTS.md                     # Hiến pháp điều hành AI Agent (quy tắc, hooks, commands)
├── beauty-ai-planner-prompt.md   # Bản quy hoạch tổng thể (File này)
├── requirements.md               # Đặc tả yêu cầu chức năng & phi chức năng
├── core-principles.md            # Các bất biến kỹ thuật & kiến trúc
│
├── frontend/                     # Phân hệ Giao diện người dùng (React 18 + Vite)
│   ├── src/
│   │   ├── pages/                # 12 trang chức năng (Home, Products, SkinQuiz...)
│   │   ├── components/           # 5 thành phần dùng chung (Navbar, Footer, ProductCard...)
│   │   ├── context/              # Quản lý trạng thái toàn cục (AppContext, i18n)
│   │   └── services/             # Lớp kết nối HTTP API (Axios client)
│   └── package.json
│
├── backend/                      # Phân hệ Máy chủ API (FastAPI + SQLAlchemy)
│   ├── main.py                   # Điểm khởi chạy FastAPI (lifespan, CORS middleware)
│   ├── database.py               # Lớp truy xuất dữ liệu lai (In-RAM DataFrames + DB)
│   ├── db_sql.py                 # Định nghĩa ORM SQLAlchemy (PostgreSQL / Supabase)
│   ├── db.json                   # Bộ nhớ lưu trữ ngoại tuyến dự phòng (Fallback)
│   └── routers/                  # 9 bộ điều hướng REST API độc lập
│
├── mcp/                          # Phân hệ Model Context Protocol (Giao thức kết nối AI)
│   ├── server.py                 # Máy chủ MCP tiêu chuẩn (FastMCP / stdio JSON-RPC)
│   ├── tools/                    # Các công cụ AI (Catalog, Recommendation, Ingredient Safety)
│   └── README.md                 # Hướng dẫn tích hợp MCP Client
│
├── sephora_data/                 # TẦNG 1: Dữ liệu THÔ gốc (Kaggle) — Chỉ đọc (Read-only)
│   ├── product_info.csv          # 8,494 sản phẩm Sephora gốc
│   └── reviews_*.csv             # 5 tập tin chứa hơn 1.1 triệu đánh giá
│
├── data/                         # Phân hệ Dữ liệu có cấu trúc (Đã qua làm sạch & xử lý)
│   ├── cleaned/                  # TẦNG 2: Dữ liệu sạch chuẩn gốc (Baseline lưu vết)
│   │   ├── products_cleaned.csv  # Dữ liệu sản phẩm sạch sau clean_data.py
│   │   └── reviews_cleaned.csv   # Dữ liệu đánh giá sạch sau clean_data.py
│   │
│   └── processed/                # TẦNG 3: Dữ liệu sẵn sàng nạp vào RAM cho AI & Recommender
│       ├── products_ready.csv    # Đã làm phẳng text cho TF-IDF & Quiz
│       ├── reviews_user_2plus.csv# Lọc người dùng có từ 2 đánh giá cho SVD
│       └── apriori_rules.csv     # 15,258 luật kết hợp khai phá
│
├── models/                       # Phân hệ Huấn luyện & Đánh giá Mô hình (Train Model)
│   ├── recommender.py            # Logic thuật toán Content-Based, SVD, Apriori
│   ├── ingredient_analyzer.py    # Logic tra cứu & đối chiếu thành phần
│   ├── evaluate_models.py        # Kịch bản đánh giá định lượng (RMSE, MAE, Precision@K)
│   └── saved/                    # Thư mục lưu trữ artifact mô hình (.pkl)
│
├── docs/                         # Tài liệu chuẩn hóa theo Syntheprise Framework
│   ├── architecture.md           # Sơ đồ kiến trúc & lưu trữ dữ liệu lai
│   ├── api-contract.md           # Hợp đồng giao tiếp REST API
│   ├── data-contracts.md         # Hợp đồng dữ liệu & lược đồ bảng
│   ├── testing-strategy.md       # Chiến lược kiểm thử & QA
│   ├── qa-governance.md          # Tiêu chí nghiệm thu & bảng rubric chấm điểm
│   ├── design-tokens.md          # Hệ thống màu sắc, kiểu chữ giao diện
│   ├── roadmap.md                # Lộ trình phát triển 4 giai đoạn
│   └── _changes/                 # Quản lý thay đổi kiến trúc (Change Specs)
│
└── scripts/                      # Kịch bản tự động hóa vận hành
    ├── clean_data.py             # Pipeline làm sạch Tầng 1 -> Tầng 2
    ├── transform_data.py         # Pipeline biến đổi Tầng 2 -> Tầng 3
    ├── doctor.py                 # Trình kiểm tra chất lượng & quy tắc bất biến
    └── train_models.py           # Kịch bản huấn luyện mô hình ngoại tuyến
```

---

## 3. Module Frontend (`frontend/`)

### 3.1. Đặc tính Kỹ thuật
- **Công nghệ cốt lõi:** React 18, Vite, React Router DOM v7
- **Ngôn ngữ:** JavaScript/JSX kết hợp TypeScript interfaces cho kiểu dữ liệu
- **Giao diện & Chuyển động:** CSS Modules/Native thuần, Framer Motion cho animation, Lucide React cho biểu tượng
- **Trực quan hóa dữ liệu:** Recharts hiển thị biểu đồ phân bổ giá, đánh giá và danh mục trong trang Quản trị
- **Quản lý phiên làm việc & Trạng thái:** React Context (`AppContext.jsx`) lưu trữ tài khoản, giỏ hàng, danh sách yêu thích và ngôn ngữ

### 3.2. Cấu trúc Trang chức năng (12 Pages)
1. `Home.jsx`: Trang chủ với Hero Banner, Danh mục nổi bật, Sản phẩm thịnh hành (Trending), và Sản phẩm chất lượng cao (Featured).
2. `Products.jsx`: Danh mục sản phẩm toàn diện hỗ trợ tìm kiếm tức thì, lọc theo danh mục, nhãn hàng, khoảng giá, đánh giá và phân trang.
3. `ProductDetail.jsx`: Chi tiết sản phẩm, bảng thành phần đầy đủ, đánh giá từ người dùng thực tế, sản phẩm tương tự và cụm "Frequently Bought Together" (Apriori).
4. `SkinQuiz.jsx`: Bộ câu hỏi chẩn đoán da 5 bước, gửi câu trả lời về API và hiển thị sản phẩm đề xuất kèm điểm số tương thích.
5. `IngredientAnalyzer.jsx`: Bảng phân tích thành phần mỹ phẩm chuyên sâu, nhận diện chất gây mụn, chất chống oxy hóa và chất kích ứng.
6. `Compare.jsx`: Bảng so sánh trực quan giữa 2 hoặc nhiều sản phẩm về giá thành, thành phần và chỉ số hài lòng.
7. `Wishlist.jsx`: Danh sách các sản phẩm đã lưu, hỗ trợ chuyển nhanh vào giỏ hàng.
8. `Cart.jsx`: Trang giỏ hàng đầy đủ cho phép điều chỉnh số lượng, áp dụng mã ưu đãi và xem trước tổng giá trị đơn hàng.
9. `Checkout.jsx`: Giao diện đặt hàng và nhập thông tin vận chuyển.
10. `Profile.jsx`: Quản lý thông tin tài khoản cá nhân, loại da đã thiết lập và lịch sử các đơn hàng đã đặt.
11. `ExpertConsult.jsx`: Giao diện chatbot tư vấn da chuyên sâu tích hợp bộ câu hỏi thường gặp (FAQ) song ngữ.
12. `SupportCenter.jsx`: Trung tâm trợ giúp người dùng và biểu mẫu gửi liên hệ hỗ trợ.
13. `AdminDashboard.jsx`: Bảng điều khiển quản trị viên với các chỉ số thống kê về danh mục, nhãn hàng, doanh thu và phản hồi.

### 3.3. Các Thành phần dùng chung (Components)
- `Navbar.jsx`: Thanh điều hướng cố định với ô tìm kiếm nhanh, giỏ hàng, nút mở modal tài khoản và bộ chọn ngôn ngữ (vi/en).
- `Footer.jsx`: Chân trang chuẩn hóa cung cấp liên kết điều hướng và thông tin chứng nhận dữ liệu Sephora.
- `ProductCard.jsx`: Thẻ hiển thị sản phẩm chuẩn với hình ảnh, giá bán, số lượt thích, xếp hạng sao và nút thêm nhanh vào giỏ/yêu thích.
- `CartDrawer.jsx`: Ngăn kéo giỏ hàng trượt từ cạnh phải màn hình giúp thao tác thêm hàng không gián đoạn trải nghiệm duyệt web.
- `AuthModal.jsx`: Cửa sổ đăng ký và đăng nhập tài khoản xác thực JWT.

---

## 4. Module Backend (`backend/`)

### 4.1. Đặc tính Kỹ thuật
- **Khung ứng dụng:** Python 3.11+ · FastAPI · Uvicorn ASGI Server
- **Kiến trúc dữ liệu:** Hybrid Storage Model (Kết hợp dữ liệu trong bộ nhớ RAM và Cơ sở dữ liệu quan hệ)
- **Xác thực & Bảo mật:** JSON Web Token (JWT HS256) thời hạn 7 ngày, mã hóa mật khẩu một chiều bằng bcrypt
- **CORS:** Cấu hình cho phép các nguồn gốc cục bộ (`localhost:5173`, `127.0.0.1:5173`)

### 4.2. Danh mục 9 API Routers độc lập
1. **Products Router (`/api/products`):**
   - `GET /api/products`: Tìm kiếm từ khóa, lọc theo danh mục, nhãn hàng, giá, sao đánh giá và phân trang.
   - `GET /api/products/categories`: Danh sách 9 danh mục chính (`primary_category`).
   - `GET /api/products/brands`: Danh sách tất cả thương hiệu có trong kho dữ liệu.
   - `GET /api/products/{product_id}`: Lấy thông tin chi tiết của một sản phẩm.
2. **Recommendations Router (`/api/recommendations`):**
   - `POST /api/recommendations/skinquiz`: Tiếp nhận phản hồi Quiz và chấm điểm theo bộ lọc 4 tầng.
   - `GET /api/recommendations/similar/{product_id}`: Gợi ý top sản phẩm tương đồng dựa trên TF-IDF.
   - `POST /api/recommendations/user`: Gợi ý sản phẩm cá nhân hóa theo ID người dùng (mô hình SVD).
   - `GET /api/recommendations/trending`: Danh sách sản phẩm có nhiều lượt yêu thích nhất (`loves_count`).
   - `GET /api/recommendations/featured`: Sản phẩm có điểm tổng hợp rating và số đánh giá cao nhất.
   - `GET /api/recommendations/frequently-bought-together/{product_id}`: Trích xuất các sản phẩm liên kết theo luật Apriori.
3. **Users Router (`/api/users`):**
   - `POST /api/users/register`: Đăng ký tài khoản mới với email, mật khẩu, họ tên, giới tính và loại da.
   - `POST /api/users/login`: Đăng nhập, xác thực mật khẩu bcrypt và cấp phát JWT Bearer token.
   - `GET /api/users/me`: Trích xuất thông tin hồ sơ của tài khoản đang đăng nhập.
   - `PUT /api/users/me`: Cập nhật thông tin hồ sơ và loại da cá nhân.
   - `GET /api/users/orders`: Lấy toàn bộ lịch sử đơn hàng của người dùng hiện tại.
4. **Reviews Router (`/api/reviews`):**
   - `GET /api/reviews/product/{product_id}`: Đọc danh sách đánh giá của sản phẩm (ưu tiên từ PostgreSQL, dự phòng DataFrame).
   - `POST /api/reviews/product/{product_id}`: Đăng bài đánh giá mới kèm điểm số và bình luận thực tế.
5. **Cart Router (`/api/cart`):**
   - `GET /api/cart`: Lấy các mục trong giỏ hàng của người dùng.
   - `PUT /api/cart`: Đồng bộ hóa trạng thái giỏ hàng từ máy khách lên máy chủ.
   - `POST /api/cart/checkout`: Chuyển đổi các mục trong giỏ hàng thành đơn hàng chính thức.
6. **Wishlist Router (`/api/wishlist`):**
   - `GET /api/wishlist`: Trả về danh sách mã sản phẩm yêu thích.
   - `POST /api/wishlist/toggle`: Thêm hoặc xóa một sản phẩm khỏi danh sách yêu thích.
7. **Consultation Router (`/api/consultation`):**
   - `POST /api/consultation/chat`: Tiếp nhận câu hỏi tư vấn, phân tích ý định (intent detection) và tự động đính kèm sản phẩm gợi ý phù hợp.
   - `GET /api/consultation/faq`: Danh sách câu hỏi giải đáp da liễu thường gặp song ngữ.
   - `POST /api/consultation/contact`: Lưu biểu mẫu gửi thông tin liên hệ hỗ trợ.
8. **Ingredients Router (`/api/ingredients`):**
   - `POST /api/ingredients/analyze`: Nhận chuỗi thành phần và đánh giá các chỉ số an toàn, chất chống lão hóa, chất gây bít tắc lỗ chân lông.
9. **Admin Router (`/api/admin`):**
   - `GET /api/admin/dashboard`: Trả về dữ liệu phân bổ toàn diện phục vụ bảng điều khiển quản trị.

---

## 5. Module MCP (`mcp/` — Model Context Protocol)

### 5.1. Mục đích & Vai trò
Module MCP biến BeautyAI thành một nền tảng mở cho các tác vụ của AI Agents. Thay vì AI phải đọc thủ công các tệp CSV dung lượng lớn hoặc truy vấn trực tiếp vào database, máy chủ MCP cung cấp giao diện chuẩn hóa qua giao thức JSON-RPC để các AI Coding Agent (Cursor, Windsurf, Antigravity) và AI Assistant truy xuất an toàn.

### 5.2. Danh mục Công cụ MCP (MCP Tools)
- `search_beauty_catalog(query, category, min_price, max_price, min_rating)`:
  Truy vấn nhanh 8,494 sản phẩm từ bộ nhớ RAM với tốc độ dưới 50ms.
- `get_product_ingredients_safety(product_id)`:
  Trích xuất danh sách thành phần, phân loại chất hoạt động bề mặt, cồn khô, hương liệu và cảnh báo da nhạy cảm.
- `run_recommendation_engine(engine_type, params)`:
  Kích hoạt một trong các thuật toán: `quiz` (lọc 4 tầng), `content_based` (TF-IDF), `collaborative` (SVD), hoặc `apriori`.
- `query_order_status(order_id)`:
  Tra cứu chi tiết và trạng thái của đơn hàng trong hệ thống giao dịch.
- `inspect_database_contracts()`:
  Đọc metadata của các bảng SQLAlchemy và kiểm tra tính toàn vẹn của dữ liệu giao dịch.

### 5.3. Cấu trúc Triển khai
```text
mcp/
├── README.md                     # Hướng dẫn thiết lập client (.cursor/mcp.json, settings)
├── server.py                     # Entrypoint chạy MCP Server (FastMCP hoặc stdio transport)
├── tools/
│   ├── catalog_tools.py          # Bộ công cụ tra cứu danh mục sản phẩm
│   ├── safety_tools.py           # Bộ công cụ kiểm tra độ an toàn thành phần
│   └── recommend_tools.py        # Bộ công cụ giao tiếp với các engine gợi ý
```

---

## 6. Module Dữ liệu (`data/` — 3 Tầng Dữ liệu & Pipeline)

### 6.1. Nguyên tắc Bất biến về Bảo vệ Dữ liệu
Dữ liệu tuyệt đối không được chỉnh sửa trực tiếp trên file gốc. Quy trình được phân thành 3 tầng độc lập để đảm bảo khả năng **so sánh trước/sau**, **truy vết nguyên nhân lỗi** và **phục hồi dữ liệu tức thời**:

```text
sephora_data/                 clean_data.py             data/cleaned/                 transform_data.py           data/processed/
[TẦNG 1: DỮ LIỆU THÔ]   ─────────────────────────→  [TẦNG 2: CLEANED BASELINE]  ─────────────────────────→  [TẦNG 3: PROCESSED SẴN SÀNG]
- product_info.csv                                  - products_cleaned.csv                                  - products_ready.csv
- reviews_*.csv (5 files)                           - reviews_cleaned.csv                                   - reviews_user_2plus.csv
(Giữ nguyên tuyệt đối)                              (Bản sạch đối chiếu gốc)                                - apriori_rules.csv
                                                                                                            (Nạp trực tiếp vào RAM)
```

### 6.2. Chi tiết 3 Tầng Dữ liệu

| Đặc điểm | Tầng 1: Dữ liệu Thô (`sephora_data/`) | Tầng 2: Cleaned Baseline (`data/cleaned/`) | Tầng 3: Processed Ready (`data/processed/`) |
|---|---|---|---|
| **Vị trí lưu trữ** | `sephora_data/` | `data/cleaned/` | `data/processed/` |
| **Mục đích sử dụng** | Lưu trữ nguyên bản từ Kaggle, làm căn cứ đối soát | Lưu trữ bản sạch chuẩn hóa ban đầu, làm mốc so sánh khoa học | Cung cấp dữ liệu đã tiền xử lý chuyên biệt cho các mô hình AI |
| **Quyền truy cập** | Read-Only (Không được ghi đè) | Bản ghi chuẩn (Chỉ cập nhật khi sửa quy tắc clean) | Có thể tạo lại bất kỳ lúc nào từ Tầng 2 |
| **Xử lý `ingredients`** | Chuỗi dạng danh sách Python hoặc giá trị trống | Chuẩn hóa, giữ cấu trúc gốc hoặc nhãn báo khuyết | Làm phẳng thành chuỗi chữ thường phân tách bằng dấu phẩy cho TF-IDF |
| **Xử lý `highlights`** | Chuỗi danh sách thô, 2,207 dòng khuyết | Khôi phục khuyết điểm dựa trên từ khóa danh mục và thành phần | Làm phẳng thành text chữ thường phục vụ so khớp từ khóa Quiz |
| **Xử lý `rating`** | Điểm số thô, có 278 giá trị trống | Áp dụng Bayesian Average co về giá trị trung bình toàn sàn (4.2) | Kế thừa từ Tầng 2 |
| **Xử lý `reviews`** | Hơn 1.1 triệu dòng chứa đánh giá trùng lặp | Loại bỏ trùng lặp, lọc rating [1, 5], khớp mã sản phẩm | Lọc tập người dùng có từ 2 đánh giá trở lên cho mô hình SVD |

### 6.3. Kịch bản Tự động hóa Dữ liệu
1. `scripts/clean_data.py`:
   Đọc dữ liệu từ `sephora_data/`, loại bỏ trùng lặp theo `product_id`, tính điểm Bayesian Average cho rating, khôi phục giá trị khuyết của `highlights` và `tertiary_category`, xuất ra `data/cleaned/products_cleaned.csv` và `data/cleaned/reviews_cleaned.csv`.
2. `scripts/transform_data.py`:
   Đọc dữ liệu từ `data/cleaned/`, làm phẳng các cột văn bản (`ingredients`, `highlights`), lọc tập đánh giá người dùng nhiều lần (`reviews_user_2plus.csv`), đồng bộ tập luật `apriori_rules.csv` sang `data/processed/`.

---

## 7. Module Huấn luyện Mô hình (`models/` — Train Model)

### 7.1. Ba Trụ cột Mô hình Gợi ý

#### Trụ cột 1: Content-Based Filtering (TF-IDF & Cosine Similarity)
- **Mục tiêu:** Gợi ý các sản phẩm có đặc tính, nhãn hiệu và thành phần tương đồng nhất khi người dùng xem một sản phẩm cụ thể.
- **Tập đặc trưng:** Ghép nối văn bản từ: `brand_name + primary_category + secondary_category + highlights + ingredients`.
- **Kỹ thuật:** `TfidfVectorizer(max_features=5000, ngram_range=(1, 2), stop_words="english")`.
- **Tối ưu hóa tài nguyên:** Ma trận độ tương đồng Cosine được tính toán động theo từng truy vấn (on-the-fly) thay vì lưu toàn bộ ma trận 8,494 × 8,494 vào bộ nhớ, tiết kiệm hơn 500MB RAM.

#### Trụ cột 2: Collaborative Filtering (TruncatedSVD Matrix Factorization)
- **Mục tiêu:** Dự đoán mức độ yêu thích của người dùng đối với các sản phẩm chưa từng xem dựa trên hành vi của các người dùng có gu thẩm mỹ tương tự.
- **Dữ liệu đầu vào:** Tập đánh giá đã lọc `reviews_user_2plus.csv` (801,416 dòng).
- **Kỹ thuật:** Xây dựng ma trận thưa người dùng - sản phẩm (`scipy.sparse.csr_matrix`), phân rã ma trận bằng `TruncatedSVD(n_components=50, random_state=42)`.
- **Đầu ra:** Vector tiềm ẩn của người dùng (`user_factors`) và sản phẩm (`item_factors`).

#### Trụ cột 3: Apriori Association Rule Mining
- **Mục tiêu:** Khám phá các mối liên kết sản phẩm thường được mua hoặc đánh giá cùng nhau ("Frequently Bought Together").
- **Quy mô tập luật:** 15,258 luật kết hợp đã được khai phá sẵn trong `apriori_rules.csv`.
- **Chỉ số xếp hạng:** Sắp xếp theo chỉ số `lift` (trung bình: 66.71, tối đa: 2,680.83) và `confidence`.

### 7.2. Thuật toán Chấm điểm Skin Quiz 4 Tầng (Deterministic Rule Engine)
Không dựa trên phỏng đoán ngẫu nhiên của mô hình đen, Skin Quiz tuân thủ quy tắc 4 tầng minh bạch:
- **Tầng 1 (Category Filtering):** Lọc chính xác danh mục cấp 3 (`tertiary_category`) theo nhu cầu người dùng.
- **Tầng 2 (Skin Type Matching):** Khớp từ khóa loại da trong `highlights` (+3 điểm).
- **Tầng 3 (Skin Concern Matching):** Khớp từng vấn đề da (mụn, lão hóa, sạm da...) trong `highlights` (+2 điểm mỗi vấn đề).
- **Tầng 4 (Price Filter & Sorting):** Lọc theo khoảng ngân sách (`price_range`), sắp xếp giảm dần theo: `Điểm khớp -> Điểm đánh giá (Rating) -> Lượt yêu thích (Loves)`.

### 7.3. Kịch bản Đánh giá Định lượng (`evaluate_models.py`)
Cung cấp các chỉ số đo lường chính xác phục vụ báo cáo chuyên môn:
- **Collaborative Filtering:** Đo lường sai số dự đoán qua RMSE (Root Mean Squared Error) và MAE (Mean Absolute Error).
- **Content-Based & Top-K:** Đo lường độ chính xác gợi ý qua Precision@K, Recall@K và NDCG@K (Normalized Discounted Cumulative Gain).

---

## 8. Hệ thống AI Agent Governance (`AGENTS.md`)

Để đảm bảo các AI Coding Agent phát triển mã nguồn an toàn, nhất quán và có thể tái sử dụng, hệ thống được cấu trúc theo 9 thành phần quản trị:

```text
Hệ thống AI Governance/
├── commands/       # Danh mục các lệnh thực thi & kịch bản CLI chuẩn hóa
├── hooks/          # Các điểm kiểm tra tự động trước khi commit hoặc merge mã
├── plans/          # Kế hoạch kiến trúc, Change Specs và lộ trình phát triển
├── reference/      # Tài liệu nguồn của sự thật (Data/API contracts, Architecture)
├── rule/           # Các quy tắc bất biến tối cao mà AI không được phép vi phạm
├── skills/         # Kỹ năng chuyên biệt đóng gói cho AI Agent thực hiện
├── test/           # Bộ kiểm thử tự động xác minh tính đúng đắn của mã
├── review/         # Danh mục đánh giá chất lượng mã và nghiệm thu theo rubric
└── code/           # Tiêu chuẩn viết mã nguồn dành riêng cho AI
```

### 8.1. Commands (Tập hợp Lệnh CLI Vận hành)
Các lệnh tiêu chuẩn mà AI Agent và lập trình viên sử dụng:
- `python scripts/doctor.py --quality-gate`: Kiểm tra toàn diện chất lượng dự án và các quy tắc bất biến.
- `python scripts/clean_data.py`: Khởi chạy pipeline làm sạch dữ liệu từ Tầng 1 sang Tầng 2.
- `python scripts/transform_data.py --verify`: Chuyển đổi dữ liệu từ Tầng 2 sang Tầng 3 và in mẫu so sánh.
- `uvicorn main:app --reload --port 8000`: Khởi chạy máy chủ backend ở chế độ phát triển.
- `npm run dev`: Khởi chạy máy chủ frontend Vite.

### 8.2. Hooks (Bộ Kiểm soát Tự động)
- **Pre-commit Hook:** Tự động quét vi phạm dấu nháy đơn trong toàn bộ các tệp `.md` trước khi chấp nhận commit.
- **Contract Verification Hook:** So khớp payload của các hàm route trong backend với tài liệu `docs/api-contract.md`.
- **Data Integrity Hook:** Đảm bảo dữ liệu tại `data/cleaned/` không bị mất mát số lượng dòng hoặc sai lệch kiểu dữ liệu cột sau khi chạy clean script.

### 8.3. Plans (Quy trình Lập kế hoạch & Quản lý Thay đổi)
- Mọi thay đổi lớn liên quan đến kiến trúc, thay đổi cấu trúc bảng hoặc thêm endpoint mới phải tạo Change Spec tại `docs/_changes/CHANGE-<ID>-<name>.md`.
- Thay đổi chỉ được triển khai vào mã nguồn sau khi đã được con người duyệt qua bản thiết kế (Human-in-the-loop).

### 8.4. Reference (Tài liệu Tham chiếu Chuẩn mực)
- `docs/architecture.md`: Bản thiết kế tổng thể kiến trúc lưu trữ lai.
- `docs/api-contract.md`: Đặc tả chi tiết từng endpoint, phương thức HTTP và mã phản hồi.
- `docs/data-contracts.md`: Cấu trúc chi tiết của 4 bảng PostgreSQL và các tệp CSV.
- `docs/traceability.md`: Bảng ánh xạ từ mục tiêu kinh doanh đến chức năng và mã nguồn.

### 8.5. Rules (5 Quy tắc Bất biến Tối cao)
1. **Quy tắc Dấu nháy Markdown:** Tuyệt đối không sử dụng dấu nháy đơn (`'abc'`) trong văn bản thường của tệp `.md`. Phải dùng dấu nháy kép (`"abc"`) hoặc định dạng mã bọc trong backticks (`` `abc` ``).
2. **Quy tắc Bảo tồn Cột Dữ liệu:** Không tạo ra các cột dư thừa mang hậu tố `_clean`. Cập nhật và làm sạch trực tiếp trên tên cột chuẩn mực.
3. **Quy tắc Tính toán Quiz 4 Tầng:** Giữ vững logic lọc: Tầng 1 (Danh mục) -> Tầng 2 (Loại da +3) -> Tầng 3 (Vấn đề da +2) -> Tầng 4 (Khoảng giá & Sắp xếp).
4. **Quy tắc Lưu trữ Lai (Hybrid Invariant):** Dữ liệu sản phẩm tĩnh luôn được nạp vào RAM dưới dạng DataFrame để đạt tốc độ phản hồi tức thì; dữ liệu người dùng và đơn hàng lưu trữ trên PostgreSQL.
5. **Quy tắc Ổn định Giao diện API:** Không thay đổi chữ ký hàm hoặc tên trường JSON mà không cập nhật tài liệu hợp đồng trước.

### 8.6. Skills (Kỹ năng Đóng gói cho AI)
- **Data Cleaning Skill:** Khả năng xử lý giá trị khuyết, lọc ngoại lai và tính toán Bayesian Average trên dữ liệu lớn.
- **Recommender Engineering Skill:** Khả năng tối ưu hóa tính toán ma trận thưa, huấn luyện SVD và khai phá luật kết hợp Apriori.
- **Contract Auditor Skill:** Khả năng đối chiếu tự động mã nguồn với các đặc tả API và Data Contract.
- **Fullstack Integration Skill:** Kết nối đồng bộ giữa giao diện React và máy chủ FastAPI.

### 8.7. Test (Kiểm thử Tự động)
- Kiểm tra tính hợp lệ của dữ liệu đầu vào thông qua Pydantic schema tại backend.
- Đánh giá khả năng dự phòng khi ngắt kết nối PostgreSQL (kiểm tra khả năng ghi nhận đơn hàng và giỏ hàng vào `db.json`).
- Kiểm thử chỉ số đánh giá của các mô hình gợi ý thông qua `evaluate_models.py`.

### 8.8. Review (Nghiệm thu & Đánh giá Chất lượng)
Bộ tiêu chuẩn đánh giá mã nguồn dựa theo khung năng lực Web Apps:
- **Mức PASS (40–50):** Chạy thông suốt luồng mua sắm, hiển thị danh mục, tìm kiếm, giỏ hàng, đăng nhập và đặt hàng.
- **Mức Intermediate (50–60):** Tương tác bất đồng bộ không tải lại trang, phân trang mượt mà, quản lý trạng thái tập trung, xác thực mã hóa an toàn.
- **Mức Credit (70–85):** Tích hợp đa mô hình gợi ý AI (TF-IDF, SVD, Apriori, Skin Quiz 4 tầng), phân tích thành phần mỹ phẩm chuyên sâu, trực quan hóa quản trị.
- **Mức Distinction (85–100):** Tách bạch phân lớp kiến trúc rõ ràng, tài liệu hóa toàn diện theo Syntheprise Framework, tích hợp giao thức mở MCP.

### 8.9. Code AI (Quy tắc Sinh mã nguồn cho AI)
- Mã nguồn Python phải luôn có type hints đầy đủ (`typing.List`, `typing.Optional`, `typing.Dict`).
- Mã nguồn React/JSX phải tách biệt giữa thành phần hiển thị giao diện và logic gọi API qua service.
- Bắt buộc xử lý ngoại lệ có chủ đích và ghi log cụ thể; không sử dụng khối `except: pass` im lặng.
- Không để lại mã rác, tệp tạm thời hoặc bình luận không liên quan trong kho lưu trữ chính thức.

---

## 9. Lộ trình Thực thi & Danh mục Nhiệm vụ (Roadmap)

| Giai đoạn | Trọng tâm | Trạng thái | Nhiệm vụ chi tiết |
|---|---|---|---|
| **Phase 1** | Khai phá Dữ liệu & Xây dựng Mô hình AI | ✅ Hoàn thành | Hoàn tất phân tích EDA, hoàn thành pipeline làm sạch 6 bước, xây dựng xong mô hình TF-IDF, SVD và trích xuất 15,258 luật Apriori. |
| **Phase 2** | Tích hợp Fullstack & Hoàn thiện Giao diện | 🔄 Đang triển khai | Tích hợp khối "Frequently Bought Together" vào trang chi tiết sản phẩm, chuẩn hóa 3 tầng dữ liệu (`products_ready.csv`), hoàn thiện giao diện tư vấn. |
| **Phase 3** | Đánh giá Mô hình Định lượng & Tinh chỉnh | ⏳ Kế hoạch | Chạy kịch bản `evaluate_models.py`, tính toán các chỉ số Precision@K, NDCG@K, RMSE, xuất báo cáo và biểu đồ phục vụ báo cáo đồ án. |
| **Phase 4** | Nghiệm thu, Soạn thảo Báo cáo & Bảo vệ | ⏳ Kế hoạch | Ánh xạ toàn bộ tài liệu kiến trúc sang các chương của báo cáo tốt nghiệp, chuẩn bị kịch bản demo trực tiếp các luồng chức năng. |

---

## 10. Hướng dẫn Dành cho AI Agent khi Bắt đầu Phiên làm việc

Khi tiếp nhận phiên làm việc mới trên kho lưu trữ BeautyAI, AI Agent phải thực hiện tuần tự:
1. **Kiểm tra môi trường:** Chạy lệnh `python scripts/doctor.py --quality-gate` để xác nhận hiện trạng tuân thủ của dự án.
2. **Nạp tri thức kiến trúc:** Đọc kỹ tài liệu này (`beauty-ai-planner-prompt.md`) và `AGENTS.md` trước khi đề xuất bất kỳ thay đổi nào.
3. **Tuân thủ quy tắc 3 tầng dữ liệu:** Tuyệt đối không sửa tệp trong `sephora_data/` hoặc ghi đè tùy tiện lên `data/cleaned/`. Khi cần dữ liệu cho engine gợi ý, nạp từ `data/processed/products_ready.csv`.
4. **Xác minh thực nghiệm:** Mọi thay đổi mã nguồn phải được kiểm tra thực tế bằng việc khởi chạy và kiểm tra phản hồi API hoặc chạy kiểm thử trước khi báo cáo hoàn thành cho người dùng.

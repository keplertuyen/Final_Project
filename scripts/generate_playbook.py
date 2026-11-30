# -*- coding: utf-8 -*-
"""
scripts/generate_playbook.py
Generates docs/Playbook_BeautyAI_V1.0.md with complete human-agent playbook.
Adheres strictly to Syntheprise Framework and AGENTS.md invariants (NO single quotes outside code blocks).
"""

import os
import re

content = """# PLAYBOOK HỢP TÁC TOÀN DIỆN NGƯỜI & AI (HUMAN-AGENT PLAYBOOK)
## Nền Tảng Thương Mại Điện Tử Mỹ Phẩm Thông Minh & Trợ Lý AI Chăm Sóc Da Cá Nhân Hóa (BeautyAI)

> **Mã tài liệu:** `DOC-PLAYBOOK-V1.0`  
> **Phiên bản:** 1.0.0 (Bản Chuẩn Triển Khai)  
> **Khung quản trị:** Syntheprise Framework v6.0.1 & Antigravity AI Code Agent Governance  
> **Mô hình phối hợp:** 1 Kỹ sư độc lập (Solo Developer / Product Owner) + 1 Trợ lý Lập trình AI Tự chủ (Antigravity Agent)  
> **Mục tiêu thực thi:** Tối thiểu 4 giờ tập trung mỗi ngày, hoàn thành toàn bộ hệ thống sau 28 ngày làm việc (4 Phase + Khởi tạo & Bàn giao).  
> **Tuyên ngôn phối hợp cốt lõi:**  
> *"AI phác thảo. Con người quyết định. Kiểm thử chứng minh. Tài liệu dẫn đường."*

---

## MỤC LỤC TỔNG QUAN

1. [Phần 0: Context Gốc & Prompt Khởi Đầu Của Session (Prompt-1.md)](#phần-0-context-gốc--prompt-khởi-đầu-của-session)
2. [Cơ Chế Phối Hợp & Quy Tắc Bất Biến (Rules of Engagement)](#cơ-chế-phối-hợp--quy-tắc-bất-biến)
3. [Nhóm Công Việc 1: Yêu Cầu Nghiệp Vụ & Quản Trị Hệ Thống (Requirements & Governance)](#nhóm-1-yêu-cầu-nghiệp-vụ--quản-trị-hệ-thống)
4. [Nhóm Công Việc 2: Giải Pháp Kỹ Thuật & Kiến Trúc Hệ Thống (Technical Solutions & Architecture)](#nhóm-2-giải-pháp-kỹ-thuật--kiến-trúc-hệ-thống)
5. [Nhóm Công Việc 3: Kế Hoạch Dự Án & Quản Trị Tiến Độ 28 Ngày (Project Plan & Sprint Roadmap)](#nhóm-3-kế-hoạch-dự-án--quản-trị-tiến-độ)
6. [Nhóm Công Việc 4: Khởi Tạo Dự Án & Thiết Lập Môi Trường (Project Initialization & Setup)](#nhóm-4-khởi-tạo-dự-án--thiết-lập-môi-trường)
7. [Nhóm Công Việc 5: Kỹ Thuật Dữ Liệu & Pipeline 3 Tầng (Data Engineering & ML Pipelines)](#nhóm-5-kỹ-thuật-dữ-liệu--pipeline-3-tầng)
8. [Nhóm Công Việc 6: Thiết Kế & Xây Dựng Cơ Sở Dữ Liệu (Database Architecture & Persistence)](#nhóm-6-thiết-kế--xây-dựng-cơ-sở-dữ-liệu)
9. [Nhóm Công Việc 7: Xây Dựng Backend (.NET 8 WebAPI & Python AI Service)](#nhóm-7-xây-dựng-backend-net-8-webapi)
10. [Nhóm Công Việc 8: Xây Dựng Frontend (React + Vite + Design Tokens)](#nhóm-8-xây-dựng-frontend-react--vite)
11. [Nhóm Công Việc 9: Hiện Thực Từng Cụm Chức Năng Cốt Lõi (Core Features Implementation)](#nhóm-9-hiện-thực-từng-cụm-chức-năng-cốt-lõi)
12. [Nhóm Công Việc 10: Kiểm Thử, Đánh Giá Mô Hình & Quality Assurance (Testing & QA)](#nhóm-10-kiểm-thử-đánh-giá-mô-hình--qa)
13. [Nhóm Công Việc 11: Triển Khai, Vận Hành Localhost & CI/CD (DevOps & Runbook)](#nhóm-11-triển-khai-vận-hành-localhost--cicd)
14. [Nhóm Công Việc 12: Thư Viện Prompt Mẫu & Sổ Tay Vận Hành Cho Antigravity](#nhóm-12-thư-viện-prompt-mẫu-cho-antigravity)

---

## PHẦN 0: CONTEXT GỐC & PROMPT KHỞI ĐẦU CỦA SESSION

Dưới đây là nguyên văn Prompt mở đầu được nhập từ Chủ dự án để định hình toàn bộ phạm vi kỹ thuật và phương pháp luận cho session làm việc này (lưu vết tại `docs/Prompt-1.md`):

```text
Tôi muốn xây dựng một hệ thống "Nền Tảng Thương Mại Điện Tử Mỹ Phẩm Thông Minh & Trợ Lý AI Chăm Sóc Da Cá Nhân Hóa (BeautyAI)" và các bản phác thảo sơ bộ về dự án đính kèm: 

* BRD: /Users/trung.huynh/Library/CloudStorage/Dropbox/Business/Projects/T.Uyen/PRD_BeautyAI_Tailored.md
* Prototype: /Users/trung.huynh/Library/CloudStorage/Dropbox/Business/Projects/T.Uyen/frontend_beautyai 

Là một BA, SA và PM, hãy review, nghiên cứu các nền tảng đang có trên thị trường, và phân tích, đánh giá và đề xuất các cập nhật nếu có. Output sẽ bao gồm: 

1. Tài liệu yêu cầu hoàn chỉnh (Software requirement specification) và đầy đủ theo tiêu chuẩn xây dựng phần mềm để cả business team, BA, developer, SA và PM đều có thể đọc và hiểu dễ dàng. Xuất ra tài liệu /Users/trung.huynh/Library/CloudStorage/Dropbox/Business/Projects/T.Uyen/BRD_BeautyAI_V1.0.md 
 
2. Dựa vào tài liệu yêu cầu của bước (1), hãy xây dựng tài liệu giải pháp kỹ thuật đầy đủ và chuẩn chỉnh của hệ thống (Web App) theo phát triển phần mềm và bao gồm ít nhất các phần sau: 
- Kiến trúc tổng quan của hệ thống
- Mô hình các component (các nhóm tính năng chính) đầy đủ của hệ thống 
- Mô hình quan hệ hướng đối tượng (ORM) của hệ thống (sẽ được tham khảo để thiết kế database) 
- Thiết kế của các business flow chính của hệ thống 
- Các công nghệ của hệ thống (khuyến dùng .NET for backend và React for Frontend) và thêm vào tất cả những công nghệ cần thiết khác. 
- AI Chatbot sẽ kết hợp predefine rules + pre AI model từ Gemini, và route sang Zalo user cho những câu hỏi chuyên sau và phức tạp. 
- Mô hình CI/CD: deploy và test trên local host (Macbook), Github 
- Framework sử dụng để phát triển software này: /Volumes/WOKRING/Projects/Syntheprise-framework kết hợp với Antigravity
- Authentication đơn giản với username và password lưu ở local database 

Xuất tài liệu ra: /Users/trung.huynh/Library/CloudStorage/Dropbox/Business/Projects/T.Uyen/Technical_Design_BeautyAI_V1.0.md

Tài liệu sẽ được tham khảo bởi SA, Dev team, BA và cả AI. 

3. Dựa vào (1) và (2) Project plan lê kế hoạch đầy đủ để tôi và Antigravity Ai Code Agent thực hiện solo dự án mỗi ngày ít nhất 4 giờ. Nên chia làm từng phase
- Thiết kế DB, project structure, kiến trúc dự án và các framework cần thiết 
- Gom thành các phase cho cho các nhóm tính năng liên quan cho toàn hệ thống 
- Testing và final Demo 

Xuất tài liệu ra: /Users/trung.huynh/Library/CloudStorage/Dropbox/Business/Projects/T.Uyen/Plan_BeautyAI_V1.0.md 

4. Cập nhật prototype (các file html và các file liên quan ) nếu cần. 

Hãy làm các việc 1,2,3,4 theo tuần tự.  

Các tài liệu dùng toàn bộ là tiếng việt.
```

### Ý Nghĩa Của Playbook Này
Playbook này là tài liệu vận hành thực chiến biến toàn bộ 3 tài liệu đặc tả trên (`BRD_BeautyAI_V1.0.md`, `Technical_Design_BeautyAI_V1.0.md`, `Plan_BeautyAI_V1.0.md`) thành một quy trình hành động chính xác từng bước (Actionable Step-by-Step SOP) cho cặp đôi lập trình: **Con người (Bạn)** và **AI Code Agent (Antigravity)**.

---

## CƠ CHẾ PHỐI HỢP & QUY TẮC BẤT BIẾN

### 1. Phân Định Trách Nhiệm (RACI Matrix)

| Lĩnh vực công việc | Con người (Solo Developer / PM) | Antigravity AI Code Agent |
| :--- | :--- | :--- |
| **Quyết định phạm vi & Thay đổi (Scope)** | **Accountable (A)** — Quyết định duyệt / bỏ tính năng | **Consulted (C)** — Đề xuất phương án, phân tích tác động |
| **Soạn thảo tài liệu & Code (Drafting)** | **Informed (I)** — Kiểm tra, phê duyệt code diff | **Responsible (R)** — Trực tiếp viết code, test, docs |
| **Chạy kiểm thử & Quality Gate** | **Accountable (A)** — Xem kết quả cuối cùng | **Responsible (R)** — Tự động chạy `doctor.py`, sửa lỗi |
| **Bảo mật & Cấu hình khóa (Keys)** | **Accountable (A)** — Cung cấp file `.env.local` | **Consulted (C)** — Kiểm tra cú pháp, không in lộ key |

### 2. Bộ Quy Tắc Bất Biến (Core Invariants)
Bất kỳ thành viên nào (kể cả AI khi tự hành) cũng phải tuân thủ nghiêm ngặt 5 bất biến:
1. **Bất biến Dấu trích dẫn Markdown:** Không bao giờ dùng dấu nháy đơn ASCII (`'abc'`) bên ngoài khối code block trong các file `.md`. Phải dùng dấu nháy kép (`"abc"`) hoặc bọc trong backticks (`` `abc` ``).
2. **Bất biến Dữ liệu 3 Tầng:**
   - Tier 1: `sephora_data/` là dữ liệu thô gốc, chỉ đọc (Read-Only).
   - Tier 2: `data/cleaned/` lưu dữ liệu đã làm sạch cơ bản, bảo toàn số cột và cập nhật in-place.
   - Tier 3: `data/processed/` lưu dữ liệu sẵn sàng cho runtime (`products_ready.csv`, `reviews_user_2plus.csv`, `apriori_rules.csv`).
3. **Bất biến Thuật toán Quiz 4 Tầng:** Phải luôn tuân thủ 4 tầng: (1) Danh mục chính xác -> (2) Loại da (+3 điểm) -> (3) Vấn đề da (+2 điểm/vấn đề) -> (4) Lọc mức giá và sắp xếp Điểm -> Rating -> Lượt yêu thích.
4. **Bất biến Lưu trữ Lai (Hybrid Storage):** Bảng dữ liệu 8.494 sản phẩm phải tải vào RAM khi khởi động để phản hồi dưới 10ms; tài khoản, giỏ hàng, đơn hàng lưu tại PostgreSQL / Supabase; có cơ chế dự phòng cục bộ `db.json`.
5. **Bất biến An toàn Y khoa:** Khi phát hiện từ khóa bệnh lý cấp tính (`viêm`, `mủ`, `corticoid`, `kem trộn`), Chatbot Lumi bắt buộc dừng tư vấn hoạt chất điều trị và hiển thị nút chuyển tiếp Chat 1-1 với Bác sĩ Da liễu qua Zalo.

---

## NHÓM 1: YÊU CẦU NGHIỆP VỤ & QUẢN TRỊ HỆ THỐNG

### 1.1. Mục tiêu
Thiết lập toàn bộ khung yêu cầu phần mềm theo tiêu chuẩn quốc tế IEEE 29148, đảm bảo tính nhất quán giữa mục tiêu kinh doanh, trải nghiệm người dùng và ràng buộc kỹ thuật.

### 1.2. Các tài liệu nền tảng
- `docs/BRD_BeautyAI_V1.0.md`: Tài liệu đặc tả 9 cụm chức năng nghiệp vụ (FR-01 đến FR-09), tiêu chuẩn phi chức năng (NFR-01 đến NFR-10), và ma trận truy vết.
- `AGENTS.md`: Hiến chương quản trị hành vi của AI Agent trong dự án.
- `requirements.md` & `core-principles.md`: Bộ nguyên tắc kỹ thuật cốt lõi.

### 1.3. Quy trình thực hiện cho Con người & AI
1. **Bước 1 (Con người):** Đọc kỹ tài liệu `docs/BRD_BeautyAI_V1.0.md` để nắm rõ danh mục **Must**, **Should**, **Could**, và đặc biệt là danh mục **`Won't`** (các tính năng không làm trong V1.0 như thanh toán quốc tế Stripe, AR soi da trực tiếp, Chatbot chẩn đoán thay bác sĩ).
2. **Bước 2 (AI Agent):** Đối chiếu mọi yêu cầu mới phát sinh với Ma trận truy xuất nguồn gốc (Traceability Matrix). Nếu phát sinh yêu cầu mới ngoài phạm vi, AI phải từ chối hoặc yêu cầu lập tài liệu RFC trong `docs/_changes/`.
3. **Bước 3 (Nghiệm thu):** Chạy kiểm tra quy chuẩn tài liệu:
   ```bash
   python scripts/doctor.py --quality-gate
   ```

### 1.4. Prompt Mẫu Cho Nhóm 1
```text
"Antigravity, hãy rà soát lại file docs/BRD_BeautyAI_V1.0.md và đối chiếu với yêu cầu [Mô tả yêu cầu mới]. Hãy cho tôi biết yêu cầu này thuộc nhóm Must, Should, Could hay Won't, và có gây xung đột với bất biến kiến trúc nào trong AGENTS.md hay không?"
```

---

## NHÓM 2: GIẢI PHÁP KỸ THUẬT & KIẾN TRÚC HỆ THỐNG

### 2.1. Mục tiêu
Hiện thực hóa tài liệu `docs/Technical_Design_BeautyAI_V1.0.md` thành kiến trúc phần mềm Clean Architecture chuẩn mực, tích hợp hài hòa giữa .NET 8 WebAPI hiện đại, microservice Python AI, và giao diện React.

### 2.2. Bản Đồ Phân Tầng Kiến Trúc (Clean Architecture)
```text
┌─────────────────────────────────────────────────────────────┐
│                 Frontend: React 18 + Vite                   │
│   (Zustand / Context, Router DOM v7, CSS Modules, Framer)   │
└──────────────────────────────┬──────────────────────────────┘
                               │ HTTPS / JSON REST API
┌──────────────────────────────▼──────────────────────────────┐
│             Presentation Layer (.NET 8 WebAPI)              │
│       Controllers (Auth, Catalog, Cart, Order, Quiz, ...)   │
├─────────────────────────────────────────────────────────────┤
│               Application Layer (Use Cases)                 │
│      Commands, Queries, DTOs, Business Rules, Mappers       │
├─────────────────────────────────────────────────────────────┤
│                 Domain Layer (Core Entities)                │
│    User, Product, Order, SkinProfile, Routine, ValueObjects │
├─────────────────────────────────────────────────────────────┤
│              Infrastructure Layer (Persistence)             │
│    EF Core + Npgsql (Supabase), In-RAM MemoryCache Store,   │
│       Python FastAPI Client, Gemini API Adapter             │
└───────────────────────┬──────────────────────────────┬──────┘
                        │                              │
       ┌────────────────▼───────────────┐     ┌────────▼──────────────┐
       │     PostgreSQL (Supabase)      │     │  FastAPI ML Service   │
       │ Users, Carts, Orders, Reviews  │     │ TF-IDF, SVD, Apriori  │
       └────────────────────────────────┘     └───────────────────────┘
```

### 2.3. Quy trình thực hiện cho Con người & AI
1. **Bước 1 (Thiết kế Interface & Contract):** AI Agent phải luôn đọc `docs/api-contract.md` trước khi viết bất kỳ endpoint controller nào. Tuyệt đối không tự ý đổi tên field trong JSON payload (ví dụ: `product_id` vs `productId`).
2. **Bước 2 (Mô hình ORM):** Sử dụng Entity Framework Core với Fluent API để cấu hình quan hệ giữa các thực thể, đảm bảo tương thích hoàn hảo giữa PostgreSQL và Dapper/In-RAM cache.
3. **Bước 3 (Thiết kế Module AI Triage):** Xây dựng bộ lọc 2 cấp trong Chatbot:
   - Cấp 1 (Deterministic Regex Rules): Bắt các từ khóa bệnh lý cấp tính (`viêm da`, `mủ`, `nhiễm corticoid`, `kem trộn`). Nếu trúng, kích hoạt ngay payload Zalo deep link.
   - Cấp 2 (Generative AI): Khi an toàn, gọi Gemini 1.5 Flash kèm Grounding context lấy từ top sản phẩm Sephora phù hợp với Skin Profile của người dùng.

---

## NHÓM 3: KẾ HOẠCH DỰ ÁN & QUẢN TRỊ TIẾN ĐỘ

### 3.1. Mục tiêu
Quản lý lịch trình 28 ngày làm việc liên tục (mỗi ngày tối thiểu 4 giờ tập trung) theo lộ trình chi tiết trong `docs/Plan_BeautyAI_V1.0.md`.

### 3.2. Lịch Trình Khung 28 Ngày Thực Hiện

| Giai đoạn | Ngày | Mục tiêu trọng tâm | Deliverables chính |
| :--- | :--- | :--- | :--- |
| **Phase 0** | Ngày 1 - 2 | Khởi tạo dự án, thiết lập công cụ, kiểm định dữ liệu | Monorepo hoàn chỉnh, Data Tier 1-3 sạch, Doctor script PASS |
| **Phase 1** | Ngày 3 - 6 | Hạ tầng dữ liệu & Cơ sở dữ liệu Hybrid | EF Core Migrations, In-RAM Data Cache, Local Fallback Store |
| **Phase 2** | Ngày 7 - 14 | Backend .NET 8 WebAPI & Python AI Engines | 9 REST Controllers, Auth JWT, ML Recommender, Gemini Chatbot |
| **Phase 3** | Ngày 15 - 22 | Frontend React + Vite & Đồng bộ State | 13 Pages, Global Context, Giỏ hàng thông minh, Skin Quiz UI |
| **Phase 4** | Ngày 23 - 26 | Tích hợp hệ thống, Cổng thanh toán & Tối ưu | Tích hợp VNPay Sandbox, Zalo deep link, Kiểm thử E2E |
| **Phase 5** | Ngày 27 - 28 | Kiểm thử toàn diện, Đóng gói CI/CD & Final Demo | Báo cáo kiểm thử 100% PASS, Docker Runbook, Video Demo |

### 3.3. Quy trình điều phối hàng ngày (Daily Standup Routine)
Mỗi ngày làm việc bắt đầu bằng chu trình 3 bước:
1. **Bước 1 (Check-in):** Con người mở prompt yêu cầu Antigravity đọc kế hoạch ngày tương ứng trong `docs/Plan_BeautyAI_V1.0.md`.
2. **Bước 2 (Execution):** Antigravity tiến hành code các file theo thứ tự ưu tiên, viết unit test đi kèm và cập nhật file `task.md`.
3. **Bước 3 (Check-out & Quality Gate):** Trước khi kết thúc 4 giờ làm việc, bắt buộc chạy:
   ```bash
   python scripts/doctor.py --quality-gate
   git status
   ```

---

## NHÓM 4: KHỞI TẠO DỰ ÁN & THIẾT LẬP MÔI TRƯỜNG

### 4.1. Mục tiêu
Chuẩn bị môi trường lập trình hoàn chỉnh trên máy chủ cục bộ (Macbook Apple Silicon / Intel), đảm bảo các SDK, môi trường ảo Python và runtime .NET hoạt động trơn tru.

### 4.2. Cấu Trúc Monorepo Chuẩn
```text
Final_Project/
├── AGENTS.md                     # Hiến chương quản trị AI Agent
├── .syntheprise-quality.yml      # Cấu hình cổng chất lượng
├── backend/                      # Backend .NET 8 WebAPI & FastAPI
│   ├── BeautyAI.Api/             # .NET 8 Solution & Projects
│   └── main.py                   # FastAPI ML Microservice
├── frontend/                     # React 18 + Vite UI
│   ├── src/pages/                # 13 trang chức năng
│   └── src/components/           # Reusable UI components
├── frontend_beautyai/            # Prototype HTML/CSS/JS độc lập
├── sephora_data/                 # Tier 1: Raw data (Read-Only)
├── data/                         # Tier 2 & Tier 3 data
│   ├── cleaned/                  # Cleaned CSVs
│   └── processed/                # Ready runtime CSVs
├── models/                       # Huấn luyện mô hình ML
│   ├── recommender.py            # TF-IDF, SVD, Apriori
│   └── saved/                    # File pkl đã lưu
├── docs/                         # Toàn bộ tài liệu quản trị
│   ├── BRD_BeautyAI_V1.0.md
│   ├── Technical_Design_BeautyAI_V1.0.md
│   ├── Plan_BeautyAI_V1.0.md
│   └── Playbook_BeautyAI_V1.0.md
└── scripts/                      # Bộ script tự động hóa & Doctor
    ├── doctor.py
    ├── clean_data.py
    └── transform_data.py
```

### 4.3. Lệnh Khởi Tạo Môi Trường Cục Bộ
Chạy lần lượt các lệnh sau trên Terminal Macbook:
```bash
# 1. Kiểm tra .NET 8 SDK
dotnet --version

# 2. Thiết lập Python Virtual Environment
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. Cài đặt dependencies Frontend
cd frontend
npm install
cd ..

# 4. Kiểm tra sức khỏe toàn hệ thống
python scripts/doctor.py --quality-gate
```

---

## NHÓM 5: KỸ THUẬT DỮ LIỆU & PIPELINE 3 TẦNG

### 5.1. Mục tiêu
Chuyển đổi tập dữ liệu Sephora khổng lồ (8.494 sản phẩm và hơn 1,1 triệu đánh giá) thành các artifact sạch, tối ưu hóa kích thước và cấu trúc để tải vào RAM phục vụ tìm kiếm mili-giây.

### 5.2. Luồng Dữ Liệu 3 Tầng Chi Tiết
```text
[Tier 1: Raw Data]
  ├── sephora_data/product_info.csv (8.494 dòng)
  └── sephora_data/reviews_*.csv (1,1 triệu dòng)
         │
         ▼  (Chạy scripts/clean_data.py)
[Tier 2: Cleaned Data]
  ├── data/cleaned/products_cleaned.csv (Làm sạch null, chuẩn hóa số, tính Bayesian rating)
  └── data/cleaned/reviews_cleaned.csv (Khử trùng lặp, ép kiểu rating 1-5)
         │
         ▼  (Chạy scripts/transform_data.py)
[Tier 3: Processed Runtime Artifacts]
  ├── data/processed/products_ready.csv (Nối cột văn bản làm giàu cho TF-IDF & Quiz)
  ├── data/processed/reviews_user_2plus.csv (Lọc user có >= 2 review cho SVD)
  └── data/processed/apriori_rules.csv (15.258 luật kết hợp cho Co-purchase gợi ý)
```

### 5.3. Huấn Luyện Các Mô Hình ML Ngoại Tuyến
Chạy script huấn luyện để tạo ra các file `.pkl` phục vụ gợi ý:
```bash
.venv/bin/python models/recommender.py
```
- **TF-IDF + Cosine Similarity:** Xây dựng ma trận đặc trưng từ `highlights`, `ingredients`, và `category` để gợi ý sản phẩm tương đồng về hoạt chất.
- **TruncatedSVD Collaborative Filtering:** Phân tích ma trận User-Product từ các khách hàng có từ 2 review trở lên để tìm kiếm hành vi mua sắm tương đồng.
- **Apriori Algorithm:** Khai phá các tập phổ biến để đề xuất mục *"Thường được mua cùng nhau"* (Frequently Bought Together).

---

## NHÓM 6: THIẾT KẾ & XÂY DỰNG CƠ SỞ DỮ LIỆU

### 6.1. Mục tiêu
Thiết lập kiến trúc lưu trữ lai (Hybrid Storage) kết hợp sức mạnh của PostgreSQL (Supabase Cloud), bộ nhớ đệm In-RAM DataFrames, và file JSON dự phòng nội bộ.

### 6.2. Sơ Đồ Thực Thể Quan Hệ (ERD Cốt Lõi)
```text
┌─────────────────┐       1:N       ┌─────────────────────┐
│      Users      ├─────────────────┤      SkinProfiles   │
│ (ID, Email, PW) │                 │ (Type, Concerns, ..)│
└────────┬────────┘                 └─────────────────────┘
         │
         │ 1:N
         ├──────────────────────────┐
         │                          │
┌────────▼────────┐        ┌────────▼────────┐
│     Orders      │        │    Wishlists    │
│ (ID, Total, ..) │        │ (ID, ProductID) │
└────────┬────────┘        └─────────────────┘
         │
         │ 1:N
┌────────▼────────┐
│   OrderItems    │
│ (ID, ProdID, ..)│
└─────────────────┘
```

### 6.3. Quy Trình Tạo Migration & Seed Dữ Liệu
1. **Bước 1:** Khởi tạo DbContext trong .NET:
   ```bash
   cd backend/BeautyAI.Api
   dotnet ef migrations add InitialCreate --output-dir Infrastructure/Migrations
   ```
2. **Bước 2:** Áp dụng migration vào cơ sở dữ liệu Supabase:
   ```bash
   dotnet ef database update
   ```
3. **Bước 3 (Kiểm tra In-RAM Store):** Xác nhận rằng khi khởi động API, file `data/processed/products_ready.csv` được nạp trọn vẹn vào `IMemoryCache` hoặc `Singleton ProductCatalog` để truy vấn sản phẩm với độ trễ dưới 5ms.

---

## NHÓM 7: XÂY DỰNG BACKEND (.NET 8 WEBAPI & PYTHON AI SERVICE)

### 7.1. Mục tiêu
Xây dựng hệ thống API backend mạnh mẽ, bảo mật, tuân thủ chặt chẽ RESTful chuẩn mực và hỗ trợ đầy đủ 9 nhóm nghiệp vụ.

### 7.2. Danh Sách 9 Controllers Trọng Tâm

| Controller | Đường dẫn gốc | Trách nhiệm chính |
| :--- | :--- | :--- |
| `AuthController` | `/api/v1/auth` | Đăng ký, đăng nhập JWT, hash mật khẩu BCrypt |
| `ProductsController` | `/api/v1/products` | Tìm kiếm, lọc đa tiêu chí, chi tiết sản phẩm từ RAM Cache |
| `QuizController` | `/api/v1/quiz` | Nhận kết quả trắc nghiệm, chạy thuật toán chấm điểm 4 tầng |
| `CartController` | `/api/v1/cart` | Thêm, sửa, xóa giỏ hàng; phát hiện xung đột hoạt chất |
| `OrderController` | `/api/v1/orders` | Tạo đơn hàng, lưu snapshot giá & tỷ giá USD/VND |
| `PaymentController` | `/api/v1/payment` | Tạo link thanh toán VNPay Sandbox, xử lý IPN callback |
| `ChatController` | `/api/v1/chat` | Triage bệnh lý, gọi Gemini AI, trả link Zalo nếu nguy cấp |
| `IngredientsController` | `/api/v1/ingredients` | Phân tích bảng INCI, tính Safety Score, cảnh báo dị ứng |
| `AdminController` | `/api/v1/admin` | Thống kê doanh thu, cập nhật tỷ giá USD/VND toàn sàn |

### 7.3. Triển Khai Logic Triage & Chuyển Hướng Zalo (Chatbot Routing)
Logic xử lý trong `ChatService.cs` hoặc `routers/chat.py`:
```csharp
public async Task<ChatResponseDto> ProcessUserMessageAsync(ChatRequestDto request)
{
    // BƯỚC 1: Kiểm tra từ khóa bệnh lý cấp tính (Deterministic Rules)
    var pathologyKeywords = new[] { "viêm", "mủ", "corticoid", "kem trộn", "lở loét", "dị ứng nặng", "nhiễm trùng" };
    bool isPathology = pathologyKeywords.Any(k => request.Message.ToLower().Contains(k));

    if (isPathology)
    {
        return new ChatResponseDto
        {
            ResponseType = "ZaloRedirect",
            Message = "CẢNH BÁO AN TOÀN Y KHOA: Tình trạng da của bạn có dấu hiệu bệnh lý viêm cấp tính hoặc nhiễm corticoid. Để đảm bảo an toàn tuyệt đối, hệ thống xin phép ngừng tư vấn mỹ phẩm tự do và kết nối bạn trực tiếp với Bác sĩ Da liễu.",
            ZaloDeepLink = "https://zalo.me/0908123456",
            SuggestedAction = "Ngưng ngay toàn bộ treatment và gửi ảnh chụp lâm sàng cho bác sĩ qua Zalo."
        };
    }

    // BƯỚC 2: Gọi Gemini 1.5 Flash nếu an toàn
    return await CallGeminiWithGroundingAsync(request);
}
```

---

## NHÓM 8: XÂY DỰNG FRONTEND (REACT + VITE + DESIGN TOKENS)

### 8.1. Mục tiêu
Xây dựng giao diện thương mại điện tử mỹ phẩm hiện đại, tinh tế, chuẩn Responsive theo bảng màu `Warm Earthy Sand & Terracotta Rose`.

### 8.2. Hệ Thống Design Tokens & CSS Modules
- **Màu sắc chủ đạo:**
  - Nền chính (`--bg-primary`): `#FAF7F2` (Warm Sand)
  - Màu thương hiệu chính (`--primary`): `#4A3728` (Deep Espresso Brown)
  - Màu nhấn (`--accent`): `#C27D60` (Terracotta Rose)
  - Màu cảnh báo an toàn (`--warning`): `#DC2626` (Red Alert)
  - Màu xác nhận an toàn (`--safe`): `#2E6F4E` (Clean Green)
- **Kiểu chữ (Typography):**
  - Tiêu đề: Playfair Display / Cormorant Garamond (Sang trọng, chuẩn Beauty Spa)
  - Nội dung: DM Sans / Inter (Dễ đọc, hiện đại)

### 8.3. Quản Lý Trạng Thái Toàn Cục (Global Context)
File `frontend/src/context/AppContext.jsx` quản lý 5 trạng thái cốt lõi:
1. `user`: Trạng thái đăng nhập và Digital Skin ID của khách hàng.
2. `cart`: Danh sách mặt hàng, số lượng và tổng tiền.
3. `wishlist`: Danh sách ID các sản phẩm đã thả tim.
4. `currency`: Chuyển đổi linh hoạt giữa `USD` ($) và `VND` (₫) với tỷ giá động.
5. `conflictAlerts`: Cảnh báo tương tác xấu phát hiện tự động khi thêm sản phẩm vào giỏ.

---

## NHÓM 9: HIỆN THỰC TỪNG CỤM CHỨC NĂNG CỐT LÕI

Dưới đây là SOP thực hiện cụ thể cho 8 cụm chức năng theo chuẩn phân đoạn:

### Cụm 1: Catalog, Bộ Lọc Đa Tiêu Chí & Tìm Kiếm Thông Minh
- **Mô tả:** Cho phép khách hàng tìm kiếm trong 8.494 sản phẩm theo tên, thương hiệu, nhóm công dụng, mức giá và loại da.
- **Action của AI:** Hiện thực component `ProductCard.jsx`, `FilterSidebar.jsx` và tích hợp hàm Debounce (300ms) khi nhập từ khóa.
- **Tiêu chí nghiệm thu:** Kết quả tìm kiếm trả về dưới 100ms; hiển thị đúng nhãn giá kép theo loại tiền tệ đang chọn.

### Cụm 2: Skin Quiz 4 Tầng & Thuật Toán Chấm Điểm Cá Nhân Hóa
- **Mô tả:** Bộ câu hỏi trắc nghiệm 5 bước xác định Loại da, Vấn đề cần trị, Mức độ nhạy cảm và Mức ngân sách.
- **Action của AI:** Viết hàm tính điểm 4 tầng (Tier 1: Category -> Tier 2: Skin type +3đ -> Tier 3: Concern +2đ/mỗi mục -> Tier 4: Sort score/rating).
- **Tiêu chí nghiệm thu:** Trả về danh sách Top Routine (Sáng / Tối) có điểm khớp `%` minh bạch; cho phép lưu kết quả vào Digital Skin ID.

### Cụm 3: Phân Tích Bảng Thành Phần INCI & Safety Score
- **Mô tả:** Khách hàng dán bảng chữ thành phần (hoặc chọn sản phẩm), hệ thống bóc tách từng chất, tra cứu từ điển an toàn.
- **Action của AI:** Viết regex phân tách dấu phẩy/chấm phẩy, map với từ điển 2.500+ chất, phân loại màu (Xanh: 1-2, Vàng: 3-6, Đỏ: 7-10).
- **Tiêu chí nghiệm thu:** Bắt chính xác các chất gây mụn (Comedogenic) và chất bảo quản độc hại (Parabens, Sulfates); hiển thị cảnh báo đỏ nếu phát hiện chất nằm trong danh sách đen dị ứng của User.

### Cụm 4: Trợ Lý Ảo Lumi AI & Điều Hướng Chuyên Gia Zalo
- **Mô tả:** Cửa sổ chat tư vấn chuyên sâu về mỹ phẩm, hỗ trợ thêm sản phẩm trực tiếp từ đoạn chat vào giỏ (Chat-to-Cart).
- **Action của AI:** Tích hợp bộ quy tắc phân loại bệnh lý, thiết kế giao diện thẻ cảnh báo y khoa kèm nút bấm deep link Zalo mở chat trực tiếp với Bác sĩ Da liễu.
- **Tiêu chí nghiệm thu:** Khi nhập câu hỏi có chứa từ `"da mưng mủ sau dùng kem trộn"`, Chatbot phản hồi cảnh báo khẩn cấp trong 0.5s và cung cấp nút mở Zalo.

### Cụm 5: Giỏ Hàng & Phát Hiện Xung Đột Hoạt Chất (Smart Conflict Detector)
- **Mô tả:** Tự động quét chéo các sản phẩm có trong giỏ hàng để phát hiện cặp hoạt chất triệt tiêu hoặc gây bỏng rát (ví dụ: `AHA/BHA + Retinol`, `Retinol + Benzoyl Peroxide`, `Vitamin C + Niacinamide nồng độ cao`).
- **Action của AI:** Viết thuật toán kiểm tra ma trận tương khắc trong `CartDrawer.jsx` và `CartPage.jsx`.
- **Tiêu chí nghiệm thu:** Khi thêm đồng thời The Ordinary Glycolic Acid 7% và Retinol 1%, giỏ hàng lập tức hiện banner màu cam cảnh báo xung đột kèm hướng dẫn tách buổi sáng/tối.

### Cụm 6: Thanh Toán Đa Tiền Tệ & Cổng VNPay Sandbox
- **Mô tả:** Khách hàng chọn thanh toán COD hoặc qua Cổng thanh toán trực tuyến VNPay bằng tiền VND (tự động chuyển đổi nếu giá gốc là USD).
- **Action của AI:** Tạo URL ký mã hash SHA512 theo tài liệu VNPay Sandbox; lưu đơn hàng với trạng thái `PendingPayment` và cập nhật thành `Paid` khi callback thành công.
- **Tiêu chí nghiệm thu:** Chuyển hướng mượt mà sang cổng test VNPay; kiểm tra đơn hàng hiển thị đúng mã giao dịch và tỷ giá thời điểm mua.

### Cụm 7: Quản Lý Hồ Sơ Cá Nhân & Digital Skin ID
- **Mô tả:** Lưu trữ kết quả trắc nghiệm da, lịch sử mua hàng, và danh sách hoạt chất dị ứng (Allergy Blacklist).
- **Action của AI:** Tạo màn hình `Profile.jsx` với tính năng thêm/xóa chất dị ứng (ví dụ: `Fragrance`, `Alcohol Denat`).
- **Tiêu chí nghiệm thu:** Khi duyệt bất kỳ sản phẩm nào có chứa chất trong Blacklist, trên ảnh sản phẩm lập tức gắn huy hiệu đỏ `"Chứa chất bạn dị ứng!"`.

### Cụm 8: Bảng Điều Khiển Quản Trị (Admin Dashboard)
- **Mô tả:** Dành cho chủ cửa hàng xem biểu đồ doanh thu, cơ cấu đơn hàng và cập nhật tỷ giá quy đổi USD/VND toàn sàn.
- **Action của AI:** Hiện thực trang `AdminDashboard.jsx`, cho phép sửa tỷ giá và lưu trực tiếp vào cơ sở dữ liệu.
- **Tiêu chí nghiệm thu:** Đổi tỷ giá từ 25.400 sang 25.500 lập tức cập nhật giá hiển thị VND trên toàn bộ catalog mà không cần sửa giá gốc USD.

---

## NHÓM 10: KIỂM THỬ, ĐÁNH GIÁ MÔ HÌNH & QUALITY ASSURANCE

### 10.1. Mục tiêu
Đảm bảo hệ thống đạt mức ổn định tuyệt đối, không có lỗi tiềm ẩn và thuật toán AI đạt độ chính xác cao theo đúng tiêu chuẩn `docs/testing-strategy.md`.

### 10.2. Thang Đo Chất Lượng & Benchmark ML
Chạy kiểm thử định lượng mô hình gợi ý:
```bash
.venv/bin/python models/evaluate_models.py
```
- **Precision@10:** Tối thiểu $\ge 0.35$ (Ít nhất 3-4 sản phẩm trong top 10 gợi ý khớp chính xác nhu cầu).
- **NDCG@10:** Tối thiểu $\ge 0.40$ (Các sản phẩm tốt nhất phải được xếp ở các vị trí đầu tiên).
- **Độ trễ API:** Tìm kiếm Catalog $\le 50\text{ms}$; Phân tích thành phần $\le 100\text{ms}$; Gợi ý Quiz $\le 200\text{ms}$.

### 10.3. Cổng Chất Lượng Syntheprise Doctor
Trước mỗi lần bàn giao, bắt buộc chạy lệnh:
```bash
python scripts/doctor.py --quality-gate
```
Chỉ được coi là ĐẠT (PASS) khi:
- 100% tài liệu không chứa dấu nháy đơn sai quy định.
- Toàn bộ dữ liệu sạch Tier 2 và Tier 3 tồn tại đầy đủ.
- Toàn bộ mô hình `.pkl` đã được build thành công.

---

## NHÓM 11: TRIỂN KHAI, VẬN HÀNH LOCALHOST & CI/CD

### 11.1. Mục tiêu
Thiết lập quy trình tự động hóa kiểm thử trên GitHub Actions và cung cấp sổ tay vận hành (Runbook) một chạm trên máy tính cá nhân.

### 11.2. Runbook Khởi Chạy Localhost (Macbook)
Mở 3 tab Terminal trên máy để khởi chạy toàn diện:
```bash
# TAB 1: Khởi chạy Backend .NET 8 WebAPI
cd backend/BeautyAI.Api
dotnet run --urls=http://localhost:5000

# TAB 2: Khởi chạy Python AI & MCP Microservice
source .venv/bin/activate
uvicorn backend.main:app --reload --port 8000

# TAB 3: Khởi chạy Frontend React
cd frontend
npm run dev
# Truy cập giao diện tại: http://localhost:5173
```

### 11.3. Khởi Chạy Bản Prototype Độc Lập
Nếu muốn trình diễn nhanh giao diện mà không cần chạy backend:
```bash
# Mở thư mục frontend_beautyai trực tiếp trong trình duyệt:
open frontend_beautyai/index.html
```

### 11.4. Pipeline GitHub Actions (`.github/workflows/ci.yml`)
Quy trình tự động kích hoạt khi push code:
1. **Lint & Doctor Hook:** Kiểm tra tính nguyên vẹn của tài liệu và format code.
2. **Backend Build & Test:** Khởi tạo .NET 8, chạy `dotnet test`, kiểm tra build.
3. **Frontend Build & Test:** Khởi tạo Node 18, chạy `npm run build`.
4. **Data Contract Check:** Đảm bảo schema API đồng nhất giữa frontend và backend.

---

## NHÓM 12: THƯ VIỆN PROMPT MẪU CHO ANTIGRAVITY

Dưới đây là các câu lệnh mẫu được chuẩn hóa để bạn sao chép và giao việc trực tiếp cho Antigravity AI Code Agent trong từng tình huống cụ thể:

### 1. Khi Bắt Đầu Một Ngày Làm Việc Mới (Daily Sprint Prompt)
```text
"Antigravity, hôm nay là Ngày [X] thuộc Phase [Y] theo tài liệu docs/Plan_BeautyAI_V1.0.md. 
Hãy đọc lại mục tiêu của Ngày [X], liệt kê các task cụ thể cần làm trong 4 giờ hôm nay, và bắt đầu thực hiện task đầu tiên. 
Hãy nhớ tuân thủ nghiêm ngặt hiến chương trong AGENTS.md và không dùng dấu nháy đơn trong file markdown."
```

### 2. Khi Yêu Cầu Code Một Controller Hoặc API Mới
```text
"Antigravity, hãy tạo Controller [TênController] trong backend .NET 8. 
Trước khi viết code, hãy đọc docs/api-contract.md để lấy đúng URI, method và schema JSON request/response. 
Sử dụng Clean Architecture: Controller gọi Application Service qua DTO, không truy cập trực tiếp DbContext. 
Hãy viết kèm Unit Test cho các case thành công và case validation lỗi."
```

### 3. Khi Yêu Cầu Code Giao Diện Frontend
```text
"Antigravity, hãy hiện thực trang [TênTrang.jsx] trong frontend/src/pages/. 
Sử dụng bảng màu Warm Earthy Sand & Terracotta Rose đã định nghĩa trong index.css. 
Đảm bảo kết nối đúng với AppContext (tiền tệ USD/VND, giỏ hàng, thông tin user). 
Kiểm tra responsive trên màn hình mobile và desktop."
```

### 4. Khi Yêu Cầu Tinh Chỉnh Thuật Toán Hoặc Triage AI
```text
"Antigravity, hãy cập nhật logic xử lý câu hỏi trong Chatbot Lumi. 
Bổ sung các từ khóa bệnh lý cấp tính mới vào bộ lọc an toàn. 
Nếu phát hiện người dùng có triệu chứng [TênTriệuChứng], trả về ngay thẻ cảnh báo y khoa màu đỏ và nút bấm mở Zalo chat 1-1 với Bác sĩ Da liễu theo đường link https://zalo.me/0908123456."
```

### 5. Khi Kết Thúc Buổi Làm Việc (Wrap-up Prompt)
```text
"Antigravity, buổi làm việc hôm nay sắp kết thúc. 
Hãy chạy python scripts/doctor.py --quality-gate để kiểm tra toàn bộ hệ thống. 
Cập nhật tiến độ vào file task.md và tóm tắt những việc đã hoàn thành hôm nay cùng những việc còn tồn đọng cho ngày mai."
```

---

## LỜI KẾT & CAM KẾT CHẤT LƯỢNG

Playbook này là kim chỉ nam đảm bảo dự án BeautyAI được phát triển với chất lượng kỹ thuật cao nhất, không bị chệch hướng hay phát sinh lỗi kiến trúc. Bằng cách kết hợp giữa **năng lực tư duy chiến lược, thẩm mỹ và quyền quyết định của bạn** cùng **tốc độ thực thi, khả năng viết code chuẩn mực và tính kỷ luật của Antigravity**, hệ thống BeautyAI sẽ hoàn thành đúng tiến độ 28 ngày, sẵn sàng phục vụ người tiêu dùng mỹ phẩm tại Việt Nam và quốc tế.
"""

# Safety verification: ensure no single-quote exists outside code blocks
print("Verifying markdown single quote invariant...")
lines = content.split("\n")
in_code = False
violations = []
for idx, line in enumerate(lines, 1):
    if line.strip().startswith("```"):
        in_code = not in_code
        continue
    if in_code:
        continue
    # Strip backticks
    cleaned = re.sub(r"`[^`]*`", "", line)
    if "\x27" in cleaned:
        violations.append((idx, line))

if violations:
    print(f"ERROR: Found {len(violations)} single-quote violations!")
    for idx, line in violations[:5]:
        print(f"  Line {idx}: {line}")
    exit(1)

out_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "Playbook_BeautyAI_V1.0.md")
with open(out_path, "w", encoding="utf-8") as f:
    f.write(content.strip() + "\n")

print(f"[SUCCESS] Generated {out_path} ({len(lines)} lines)")

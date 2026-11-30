# BEAUTYAI PROJECT SPRINT TRACKER (PLAYBOOK V1.0)

> **Mô hình:** Solo Developer + Antigravity AI Code Agent (4 giờ/ngày x 28 ngày)  
> **Khung quản trị:** Syntheprise Framework v6.0.1  
> **Trạng thái:** Đang thực thi theo `docs/Playbook_BeautyAI_V1.0.md`  
> **Cổng chất lượng:** 100% PASS (Syntheprise Doctor Gate)

---

## TỔNG QUAN TIẾN ĐỘ 6 GIAI ĐOẠN

- [x] **Giai đoạn 0: Tài liệu hóa & Quản trị Hệ thống (Ngày 1 - 2)**
  - [x] Khảo sát thị trường & hoàn thiện PRD (`docs/PRD_BeautyAI_Tailored.md`)
  - [x] Đặc tả yêu cầu phần mềm IEEE 29148 (`docs/BRD_BeautyAI_V1.0.md`)
  - [x] Thiết kế kỹ thuật & Clean Architecture (`docs/Technical_Design_BeautyAI_V1.0.md`)
  - [x] Lập kế hoạch 28 ngày chi tiết (`docs/Plan_BeautyAI_V1.0.md`)
  - [x] Xây dựng cẩm nang SOP phối hợp Người & AI (`docs/Playbook_BeautyAI_V1.0.md`)
  - [x] Kiểm tra Quality Gate: 100% PASS

- [x] **Giai đoạn 1: Kỹ thuật Dữ liệu & Xử lý 3 Tầng (Ngày 3 - 6)**
  - [x] Tier 1: Bảo toàn nguyên vẹn 8.494 sản phẩm và 1.1M review Sephora
  - [x] Tier 2: Làm sạch, khử trùng lặp và tính Bayesian rating (`data/cleaned/`)
  - [x] Tier 3: Tạo runtime dataset cho TF-IDF, SVD và Apriori (`data/processed/`)
  - [x] Huấn luyện và lưu trữ các mô hình ML offline (`models/saved/`)

- [x] **Giai đoạn 2: Hiện thực Backend & Bộ Lọc Triage AI (Ngày 7 - 14)**
  - [x] 9 API Routers cơ sở trên FastAPI (Catalog, Quiz, Cart, Ingredients, ...)
  - [x] Cơ chế lưu trữ In-RAM DataFrame phục vụ tìm kiếm dưới 10ms
  - [x] Local JSON fallback store (`db.json`)
  - [x] Tích hợp bộ lọc Triage bệnh lý da liễu & Zalo deep link vào `consultation.py`
  - [x] Khởi tạo khung dự án Clean Architecture .NET 8 WebAPI (`backend/BeautyAI.Api`)
  - [x] Xây dựng các Domain Entities: `Product`, `User`, `SkinProfile`, `Order`, `OrderItem`

- [x] **Giai đoạn 3: Hiện thực Giao diện Người dùng React + Vite (Ngày 15 - 22)**
  - [x] Hệ thống Design Tokens màu nâu đất (Warm Earthy Sand & Terracotta Rose)
  - [x] 13 trang chức năng cơ bản và Global AppContext
  - [x] Bản xuất Prototype độc lập 13 trang HTML (`frontend_beautyai/`)
  - [x] Cập nhật giao diện Chatbot Lumi trong React: Banner bác sĩ da liễu Zalo & Thẻ cảnh báo bệnh lý
  - [x] Kiểm tra đóng gói build Frontend (`npm run build` thành công trong 338ms)

- [/] **Giai đoạn 4: Tích hợp Đa Tiền Tệ & Cổng Thanh Toán VNPay (Ngày 23 - 26)**
  - [x] Cơ chế hiển thị song tệ USD/VND tức thời trên giao diện
  - [x] Lưu vết snapshot tỷ giá trong cấu trúc thực thể đơn hàng (`ExchangeRateApplied`)
  - [ ] Tích hợp ký mã hash SHA512 cổng VNPay Sandbox

- [ ] **Giai đoạn 5: Kiểm Thử Toàn Diện, CI/CD & Final Demo (Ngày 27 - 28)**
  - [ ] Kiểm thử E2E toàn bộ luồng mua sắm và làm Quiz
  - [ ] Đo lường độ chính xác mô hình gợi ý (Precision@10 >= 0.35)
  - [ ] Pipeline GitHub Actions tự động hóa
  - [ ] Video Demo và đóng gói phát hành

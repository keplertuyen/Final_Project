# BeautyAI — Design Tokens & Nguyên tắc UI/UX

> Tài liệu này đặc tả quy chuẩn thiết kế giao diện (Design System) cho Frontend của ứng dụng BeautyAI, phản ánh đúng giao diện màu nâu ấm trung tính hiện tại của trang web và đồng bộ 100% với các biến CSS trong codebase.

## 1. Bảng màu (Neutral Warm Light Mode)

Hệ thống sử dụng phong cách thiết kế Warm Neutral Beige (Kem/nâu ấm trung tính) làm nền chủ đạo kết hợp phông chữ Serif sang trọng, tạo cảm giác thanh lịch, tự nhiên (organic) và tinh tế cho sản phẩm chăm sóc sắc đẹp. Các màu sắc được định nghĩa bằng biến CSS tương ứng như sau:

| Tên biến CSS | Giá trị HEX / RGBA | Vai trò & Hướng dẫn sử dụng |
|---|---|---|
| `--primary` | `#8F755F` | Màu nâu ấm trung tính chính cho nút nhấn chính, active tab, và điểm nhấn thương hiệu. |
| `--primary-dark` | `#6E5642` | Màu nâu sẫm cho tiêu đề lớn, logo, trạng thái hover của nút bấm chính. |
| `--primary-light` | `#B09B8A` | Màu nâu cát sáng cho các đường viền mỏng hoặc nút bấm phụ. |
| `--primary-glow` | `rgba(143, 117, 95, 0.15)` | Phiên bản mờ (glow) của màu nâu chính, dùng làm nền mờ hoặc hiệu ứng đổ bóng. |
| `--secondary` | `#A39182` | Màu nâu đất nhạt dùng cho nút phụ hoặc tiêu đề nhóm thông tin. |
| `--secondary-light` | `#C5B9AE` | Màu cát xám sáng hỗ trợ phối màu cho các vùng thông tin phụ. |
| `--accent` | `#C39B75` | Màu nâu nhạt ánh vàng dùng làm màu tương phản hỗ trợ. |
| `--accent-green` | `#5BB094` | Màu xanh ngọc dịu nhẹ cho nhãn "Clean", "Organic", "Vegan". |
| `--accent-red` | `#D25E5E` | Màu đỏ đất dịu cho nhãn hết hàng, thông báo lỗi hoặc giá đang sale. |
| `--bg-primary` | `#F8F6F2` | Màu kem nhạt mịn màng làm nền chính toàn trang (Màn hình Home, Explore). |
| `--bg-secondary` | `#F3EFEA` | Màu kem sẫm hơn một chút cho các banner phụ hoặc chân trang (Footer). |
| `--bg-card` | `#FFFFFF` | Màu trắng tinh khôi làm nền nổi bật cho các Product Card và Panel bộ lọc. |
| `--bg-card-hover` | `#FCFAF7` | Hiệu ứng nền khi người dùng di chuột (hover) trên Product Card. |
| `--bg-elevated` | `#EFEAE2` | Màu kem sẫm làm nền cho các dropdown menu, popover hoặc thẻ nổi. |
| `--glass-bg` | `rgba(255, 255, 255, 0.65)` | Nền thủy tinh mờ (Glassmorphism) kết hợp hiệu ứng blur của kính. |
| `--glass-border` | `rgba(143, 117, 95, 0.12)` | Đường viền mỏng màu nâu ấm siêu mờ cho các thành phần glass. |
| `--glass-hover` | `rgba(255, 255, 255, 0.85)` | Nền thủy tinh sáng rõ hơn khi di chuột qua. |

### Dải màu chuyển sắc (Gradients)
- `--gradient-hero`: `linear-gradient(135deg, #F8F6F2 0%, #F0EAE1 50%, #F8F6F2 100%)` — Gradient nền mượt cho banner Hero trang chủ.
- `--gradient-primary`: `linear-gradient(135deg, #8F755F, #B09B8A)` — Gradient từ nâu ấm sang nâu cát sáng cho các nút nhấn chính và tiêu đề nổi bật.
- `--gradient-card`: `linear-gradient(145deg, #FFFFFF, #FBF9F6)` — Gradient tinh tế tạo chiều sâu cho các thẻ sản phẩm.
- `--gradient-accent`: `linear-gradient(90deg, #8F755F 0%, #C39B75 100%)` — Điểm nhấn chuyển sắc sinh động từ nâu ấm sang vàng cát.

---

## 2. Hiệu ứng Bóng đổ & Chuyển động (Shadows & Transitions)

Để giao diện sống động và có chiều sâu nhưng vẫn giữ nét tự nhiên, hệ thống sử dụng các hiệu ứng bóng đổ màu nâu đất ấm thay vì màu đen mặc định:

- `--shadow-sm`: `0 2px 8px rgba(45, 37, 32, 0.05)` — Bóng đổ nhẹ cho phần tử nhỏ (input, tag).
- `--shadow-md`: `0 8px 24px rgba(45, 37, 32, 0.08)` — Bóng đổ vừa cho dropdown, hover card.
- `--shadow-lg`: `0 16px 40px rgba(45, 37, 32, 0.12)` — Bóng đổ sâu cho modal, giỏ hàng nổi.
- `--shadow-glow`: `0 0 20px rgba(143, 117, 95, 0.1)` — Hiệu ứng phát sáng màu nâu ấm dịu khi hover trên thẻ.
- `--shadow-glow-strong`: `0 0 35px rgba(143, 117, 95, 0.2)` — Phát sáng nâu ấm mạnh mẽ cho chatbot hoặc nút hành động quan trọng.

### Tốc độ chuyển động (Transitions)
- `--transition-fast`: `150ms ease` — Dành cho hover hiệu ứng đơn giản (đổi màu chữ, đổi viền).
- `--transition-base`: `250ms ease` — Dành cho hiệu ứng phóng to thẻ, trượt danh mục.
- `--transition-slow`: `400ms ease` — Dành cho mở modal hoặc hiệu ứng chuyển trang mượt mà.

---

## 3. Typography (Font & Cỡ chữ)

- **Phông chữ Serif sang trọng (Display Font)**: Mang lại cảm giác cao cấp, đáng tin cậy.
  * Biến CSS: `--font-display` (`Playfair Display`, Georgia, serif).
  * Ứng dụng: Dành riêng cho tiêu đề chính (ví dụ: "Discover Your Natural Beauty with AI", "Explore Products", "Take Skin Quiz").
- **Phông chữ Sans-serif hiện đại (Body Font)**: Đảm bảo độ rõ nét, dễ đọc trên mọi thiết bị.
  * Biến CSS: `--font-body` (`DM Sans`, system-ui, sans-serif).
  * Ứng dụng: Văn bản nội dung, mô tả sản phẩm, thông số bộ lọc, phản hồi của khách hàng.
- **Chữ số**: Sử dụng `font-variant-numeric: tabular-nums` cho các bảng giá để chữ số căn thẳng hàng theo chiều dọc, giúp người dùng dễ dàng so sánh giá.

---

## 4. Bố cục & Khoảng cách (Layout & Spacing)

- **Quy chuẩn khoảng cách**: Spacing tuân thủ bội số của 8px để đạt độ cân xứng thị giác cao nhất.
  * Spacing: `4px` (xs) / `8px` (sm) / `16px` (md) / `24px` (lg) / `32px` (xl) / `48px` (2xl) / `64px` (3xl).
- **Bo góc (Border Radius)**:
  * `--radius-sm` (`6px`): Bo góc cho Input, Dropdown.
  * `--radius-md` (`12px`): Bo góc cho các nút Add to Cart, bộ lọc hoặc chat bubble.
  * `--radius-lg` (`16px`): Bo góc cho Product Card, Banner hoặc thẻ phân tích thành phần.
  * `--radius-xl` (`24px`): Bo góc cho các Modal, Quiz Container lớn.
  * `--radius-full` (`9999px`): Bo góc cho các Badge, ngôn ngữ hoặc nút tròn.

---

## 5. Hướng dẫn thiết kế Giao diện thực tế (UX Guidelines)

- **Trực quan hóa đánh giá (Ratings)**: Biểu tượng ngôi sao luôn hiển thị bằng màu vàng cam dịu, xếp ngang với số lượng review trong dấu ngoặc đơn (ví dụ: `(12)`).
- **Hộp thoại tư vấn Chatbot**: Nút tròn nổi ở góc màn hình có màu chủ đạo `--primary` chứa icon chat màu trắng. Giao diện tin nhắn của bot sử dụng bong bóng chat màu kem nhạt, phân biệt rõ ràng với bong bóng chat của user.
- **Trình bày bộ lọc sản phẩm (Filters)**: Thẻ bộ lọc bên trái có nền trắng tinh khiết (`--bg-card`), bao quanh bởi đường viền nhạt 1px (`--glass-border`), chứa các checkbox danh mục và thanh trượt giá rõ ràng, dễ thao tác.
- **Thẻ sản phẩm (Product Card)**: Sử dụng cấu trúc ảnh căn giữa trên nền xám kem nhạt của ảnh gốc Sephora, có nhãn "NEW" màu nâu ấm hoặc xanh góc trên, tiêu đề sản phẩm màu đậm (`--text-primary`), và nút "Add to Cart" màu nâu ấm trung tính phủ dưới.

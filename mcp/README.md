# BeautyAI — Model Context Protocol (MCP) Server

> **Vai trò:** Cung cấp giao diện chuẩn hóa Model Context Protocol (JSON-RPC) giúp các AI Coding Agent (Cursor, Claude Desktop, Antigravity, Windsurf) truy vấn trực tiếp kho sản phẩm, phân tích thành phần và kích hoạt các mô hình gợi ý của BeautyAI.

---

## 1. Danh mục Công cụ MCP Cung cấp

| Tên công cụ | Mô tả chức năng |
|---|---|
| `search_products` | Tìm kiếm và lọc trong số 8,494 sản phẩm Sephora theo tên, danh mục, thương hiệu, khoảng giá và sao đánh giá. |
| `get_product_detail` | Lấy chi tiết thông số kỹ thuật, bảng thành phần và nhãn đặc trưng (`highlights`) của một sản phẩm qua `product_id`. |
| `analyze_ingredients` | Phân tích chuỗi danh sách thành phần mỹ phẩm, kiểm tra chất gây kích ứng, chất bít tắc chân lông và chất an toàn. |
| `recommend_skin_quiz` | Chạy bộ giải thuật chấm điểm 4 tầng (lọc danh mục, cộng điểm loại da, cộng điểm vấn đề da, lọc giá và sắp xếp). |
| `get_similar_products` | Trích xuất top sản phẩm có độ tương đồng cao nhất dựa trên ma trận TF-IDF Content-Based. |
| `get_bought_together` | Tìm kiếm combo sản phẩm thường được mua hoặc đánh giá cùng nhau theo luật kết hợp Apriori. |

---

## 2. Hướng dẫn Tích hợp vào AI Client

### 2.1. Cấu hình cho Cursor / Windsurf (`.cursor/mcp.json`)

```json
{
  "mcpServers": {
    "beautyai": {
      "command": "python",
      "args": [
        "/Users/trucuyen/Documents/Final_Project/mcp/server.py"
      ],
      "env": {
        "PYTHONPATH": "/Users/trucuyen/Documents/Final_Project"
      }
    }
  }
}
```

### 2.2. Cấu hình cho Claude Desktop

Thêm đoạn cấu hình sau vào tệp `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "beautyai-tools": {
      "command": "/Users/trucuyen/Documents/Final_Project/.venv/bin/python",
      "args": [
        "/Users/trucuyen/Documents/Final_Project/mcp/server.py"
      ],
      "env": {
        "PYTHONPATH": "/Users/trucuyen/Documents/Final_Project"
      }
    }
  }
}
```

---

## 3. Kiểm thử Máy chủ MCP Cục bộ

Chạy kịch bản kiểm tra danh sách công cụ bằng cách gửi thông điệp JSON-RPC qua đường dẫn chuẩn:

```bash
echo '{"jsonrpc": "2.0", "id": 1, "method": "tools/list"}' | .venv/bin/python mcp/server.py
```

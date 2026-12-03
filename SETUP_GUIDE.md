# Hướng dẫn Setup Full — Slide Taste Harness

Tài liệu này hướng dẫn cài đặt trọn bộ môi trường cho **Slide Taste Harness** trên **Windows (Git Bash)**, **macOS/Linux** và kết nối với **Claude Code**, **OpenAI Codex CLI**, **Antigravity IDE (AGY)** cùng **Official Canva Remote MCP**.

---

## 1. Giải nén & Chuẩn bị thư mục

Giải nén file `slide-taste-harness.zip` vào thư mục làm việc của bạn, sau đó mở terminal (Git Bash / PowerShell / Terminal) tại thư mục gốc `slide-taste-harness/`.

Cấu trúc cốt lõi sau khi giải nén:
```text
slide-taste-harness/
├── SYSTEM_PROMPT.md                 # Điều phối pipeline 5 giai đoạn
├── CLAUDE.md                        # Entry point cho Claude Code
├── AGENTS.md                        # Entry point cho OpenAI Codex
├── .mcp.json                        # Cấu hình Official Canva MCP (Claude Code / AGY)
├── .codex/config.toml               # Cấu hình Official Canva MCP (Codex CLI)
├── .agent/                          # Rules, Skills và Workflow /mimic-slide-taste (AGY)
├── .claude/skills/                  # Skills đồng bộ cho Claude Code
├── schemas/                         # 4 JSON Schema chuẩn hóa dữ liệu
├── tools/
│   ├── requirements.txt
│   ├── canva_mcp_adapter.md
│   ├── LOCAL_AGENT_BUILD_GUIDE.md
│   └── scripts/                     # 6 script Python chạy sẵn
└── workspace/
    ├── reference_slides/            # Thả ảnh slide mẫu vào đây
    ├── raw_data/                    # Thả dữ liệu thô vào đây
    └── output/                      # Kết quả JSON, ảnh chart, PPTX, preview
```

---

## 2. Cài đặt môi trường Python (Local Tools)

Yêu cầu **Python 3.10+**.

### Windows (Git Bash)
```bash
python -m venv .venv
source .venv/Scripts/activate
pip install --upgrade pip
pip install -r tools/requirements.txt
```

### macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r tools/requirements.txt
```

### Kiểm tra nhanh 6 Local Tools
```bash
python tools/scripts/measure_text_fit.py --text "Test typography fit" --font-size 28 --box-width-pct 80 --box-height-pct 12
```
Nếu trả về JSON có `"fits": true` là môi trường Python đã sẵn sàng.

---

## 3. Kết nối Official Canva Remote MCP

Endpoint chính thức của Canva: `https://mcp.canva.com/mcp` (Streamable HTTP + OAuth 2.0).

### A. Claude Code
File `.mcp.json` đã được cấu hình sẵn ở thư mục gốc:
```json
{
  "mcpServers": {
    "canva": {
      "type": "http",
      "url": "https://mcp.canva.com/mcp"
    }
  }
}
```
Hoặc thêm trực tiếp qua CLI:
```bash
claude mcp add --transport http canva https://mcp.canva.com/mcp
```
Mở `claude` trong thư mục `slide-taste-harness/`, chạy `/mcp` để xác thực OAuth với tài khoản Canva của bạn.

### B. OpenAI Codex CLI
File `.codex/config.toml` đã được cấu hình sẵn:
```toml
[mcp_servers.canva]
url = "https://mcp.canva.com/mcp"
```
Chạy `codex` tại thư mục `slide-taste-harness/` và hoàn tất đăng nhập OAuth khi được nhắc.

### C. Antigravity IDE (AGY)
1. Mở thư mục `slide-taste-harness/` làm workspace trong Antigravity IDE.
2. IDE tự nhận diện `.agent/rules/`, `.agent/skills/`, và workflow `.agent/workflows/mimic-slide-taste.md`.
3. Trong phần cấu hình MCP Server của Antigravity, trỏ tới `.mcp.json` hoặc thêm server mới:
   - **Name:** `canva`
   - **Type:** `http` (Streamable HTTP)
   - **URL:** `https://mcp.canva.com/mcp`
4. Hoàn tất xác thực OAuth Canva.

---

## 4. Cách vận hành Pipeline 5 giai đoạn

### Bước 1: Chuẩn bị đầu vào
1. Đặt **1 hoặc nhiều ảnh slide mẫu** (`.png`, `.jpg`) vào `workspace/reference_slides/`.
2. Đặt **dữ liệu thô** (`.csv`, `.json`, `.md`, `.txt`, hoặc ảnh cần chèn) vào `workspace/raw_data/`.

### Bước 2: Kích hoạt Agent
- **Trên Antigravity IDE (AGY):** gõ lệnh `/mimic-slide-taste`
- **Trên Claude Code / Codex:** dùng prompt mẫu:
  ```text
  Thực thi trọn bộ pipeline 5 giai đoạn trong SYSTEM_PROMPT.md:
  1. Trích xuất Style DNA từ ảnh trong workspace/reference_slides/.
  2. Xử lý dữ liệu trong workspace/raw_data/ thành content_plan.json có Action Title và Comparison Intent rõ ràng.
  3. Sáng tạo bố cục mới đúng gu (không copy tọa độ 1:1) và kiểm tra độ vừa chữ bằng measure_text_fit.py.
  4. Dựng slide theo Mode A (PPTX -> Canva MCP) và export preview PNG.
  5. Chấm điểm Deck Cohesion >= 80/100 (tối đa 3 vòng patch).
  ```

### Bước 3: Chọn chế độ thực thi Canva (Mode A vs Mode B)
- **Mode A — Precision PPTX-to-Canva (Khuyên dùng cho slide nhiều số liệu, bảng biểu):**
  Agent chạy `build_styled_pptx.py` tạo `workspace/output/generated_deck.pptx` chuẩn xác từng pixel, rồi đẩy lên Canva qua `import-design-from-url` (hoặc mở trực tiếp file `.pptx` trong Canva nếu không dùng public URL tạm).
- **Mode B — Canva MCP Native (Cho slide visual/editorial nhanh):**
  Agent xử lý trước ảnh/biểu đồ ở local (`style_image_asset.py`, `render_styled_chart.py`), upload asset lên Canva MCP, gọi `generate-design` với prompt khóa từ `style_dna.json`, sau đó chỉnh in-place và export PNG để chấm điểm Audit.

---

## 5. Xử lý lỗi thường gặp

| Vấn đề | Nguyên nhân | Cách xử lý |
| :--- | :--- | :--- |
| Lỗi thiếu font khi chạy `measure_text_fit.py` hoặc `build_styled_pptx.py` | Font của slide mẫu chưa cài trên máy local | Cài font tương ứng vào hệ thống hoặc khai báo `heading_fallback` / `body_fallback` trong `workspace/output/style_dna.json`. |
| Canva MCP không import được `.pptx` từ đường dẫn local | `import-design-from-url` yêu cầu URL công khai | Dùng link tạm (Cloudflare Tunnel / S3 presigned) hoặc kéo thả trực tiếp `workspace/output/generated_deck.pptx` vào Canva rồi cung cấp `design_id` cho agent chạy Stage 5. |
| Điểm Cohesion < 80 liên tục | Nội dung thô quá dày cho 1 slide | Yêu cầu `skill-data-storyteller` tách dữ liệu thành 2 slide thay vì ép cỡ chữ nhỏ hơn 12pt. |

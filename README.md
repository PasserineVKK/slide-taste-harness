# Slide Taste Harness (Style & Taste Transfer Agent System)

Bộ harness giúp AI Agent (Claude Code, OpenAI Codex, Antigravity IDE / AGY, DeepSeek Harness) học **Design DNA** (gu thẩm mỹ, nhịp điệu bố cục, typography voice, cách xử lý ảnh và trình bày số liệu) từ 1 hoặc nhiều slide mẫu, sau đó tự sáng tạo bố cục mới cho nội dung phức tạp mà vẫn đạt độ đồng bộ phong cách **>= 80/100** khi đặt cạnh slide mẫu.

**Mặc định trình chiếu hội nghị (`conference_pitch`):** title >= 32pt, body >= 18pt, chú thích >= 12pt, tối đa 36 từ và ít nhất 35% khoảng trắng mỗi slide. Có thể chọn `reading_deck` hoặc `strict_reference` khi cần. Stage 3 và Stage 5 chạy `audit_conference_composition.py` để chặn vi phạm trước khi bàn giao.

## Kiến trúc 5 giai đoạn

1. **Style DNA & Taste Extraction** (`skill-style-dna-extractor` + `extract_color_dna.py`) -> `style_dna.json`
2. **Data Intent & Narrative** (`skill-data-storyteller`) -> `content_plan.json`
3. **Taste-Aligned Composition** (`skill-taste-composer` + `measure_text_fit.py`) -> `slide_composition.json`
4. **Asset Prep & Canva Execution** (`render_styled_chart.py`, `style_image_asset.py`, `build_styled_pptx.py` + Official Canva MCP)
5. **Deck Cohesion Audit Loop** (`skill-aesthetic-critic` + `deck_cohesion_metrics.py`, tối đa 3 vòng lặp sửa cục bộ qua `patch_ops.json`)

---

## Quick Start (4 bước)

1. **Clone repository:**
   ```bash
   git clone https://github.com/PasserineVKK/slide-taste-harness.git
   cd slide-taste-harness
   ```
2. **Cài đặt môi trường Python (3.10+):**
   ```bash
   python -m venv .venv
   # Windows (Git Bash):
   source .venv/Scripts/activate
   # macOS / Linux:
   source .venv/bin/activate

   pip install -r tools/requirements.txt
   ```
3. **Chuẩn bị dữ liệu đầu vào:**
   - Thả 1 hoặc nhiều ảnh slide mẫu (`.png`, `.jpg`) vào `workspace/reference_slides/`.
   - Thả dữ liệu thô (`.csv`, `.json`, `.md`, `.txt`, hoặc ảnh cần chèn) vào `workspace/raw_data/`.
4. **Mở dự án bằng Agent và chạy pipeline:**
   - **Antigravity IDE (AGY):** mở thư mục dự án, chạy `/mimic-slide-taste`.
   - **Claude Code / OpenAI Codex:** mở tại thư mục gốc và yêu cầu chạy pipeline 5 giai đoạn trong `SYSTEM_PROMPT.md`.
   - **DeepSeek Harness (DSH):** cài plugin `dsh-plugin/` hoặc kết nối `tools/mcp_server.py` (xem mục bên dưới).

---

## Kết nối Official Canva Remote MCP

Endpoint chính thức của Canva: `https://mcp.canva.com/mcp` (Streamable HTTP + OAuth).

* **Claude Code:** File `.mcp.json` đã được cấu hình sẵn ở thư mục gốc. Hoặc chạy:
  ```bash
  claude mcp add --transport http canva https://mcp.canva.com/mcp
  ```
* **OpenAI Codex CLI:** File `.codex/config.toml` đã khai báo sẵn `mcp_servers.canva`. Chạy `codex` trong thư mục dự án và xác thực OAuth khi được yêu cầu.
* **Antigravity IDE (AGY):** Quy tắc và kỹ năng nằm sẵn tại `.agent/rules/`, `.agent/skills/`, và workflow `.agent/workflows/mimic-slide-taste.md`. Trong cấu hình MCP của Antigravity, trỏ tới `.mcp.json` hoặc thêm server `canva` (`https://mcp.canva.com/mcp`).

---

## Cài đặt cho DeepSeek Harness (DSH)

### Cách 1: Cài Bundle trực tiếp từ GitHub / Local — Khuyên dùng
Repo gốc đã khai báo sẵn `package.json` (`dsh.bundle`) và `cordis.patch.yml` kèm bản build sẵn tại `dsh-plugin/dist/`:
1. Trong **DeepSeek Harness Desktop**, mở **Plugins -> Install**, dán trực tiếp URL GitHub:
   ```text
   https://github.com/PasserineVKK/slide-taste-harness.git
   ```
   Hoặc cài bằng CLI:
   ```bash
   dsh plugin add https://github.com/PasserineVKK/slide-taste-harness.git
   ```
2. *(Nếu bạn sửa mã TypeScript trong `dsh-plugin/src/`)* chạy lại build tại thư mục `dsh-plugin/`:
   ```bash
   cd dsh-plugin && pnpm install && pnpm build && cd ..
   ```
3. Kích hoạt plugin `dsh-plugin-slide-taste-harness` — agent tự động nạp `SYSTEM_PROMPT.md`, 7 rules, 4 skills và 7 local tools.

### Cách 2: Kết nối qua `dsh-mcp-client` (Không cần build TypeScript)
1. Cài thêm thư viện MCP cho `.venv`:
   ```bash
   pip install "mcp>=1.0.0"
   ```
2. Cài plugin `dsh-mcp-client` trong DeepSeek Harness và thêm 2 MCP server:
   - **Remote HTTP (Canva):** `https://mcp.canva.com/mcp`
   - **Local stdio (Slide Taste Harness tools):** `python tools/mcp_server.py` (chạy tại thư mục gốc repo, ưu tiên `.venv/Scripts/python.exe` hoặc `.venv/bin/python`).

> **Lưu ý Vision Model:** Trên DeepSeek Harness, hãy cấu hình model có hỗ trợ **Vision** cho **Stage 1** (đọc và phân tích thị giác slide mẫu trong `workspace/reference_slides/`) và **Stage 5** (chấm điểm ảnh `workspace/output/preview_vN.png`).

---

Xem hướng dẫn chi tiết từng bước tại [SETUP_GUIDE.md](SETUP_GUIDE.md) và đặc tả CLI tại [tools/LOCAL_AGENT_BUILD_GUIDE.md](tools/LOCAL_AGENT_BUILD_GUIDE.md).

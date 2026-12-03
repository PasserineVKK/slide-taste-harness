# Local Agent Build & Extension Guide

Các tool cốt lõi trong `tools/scripts/` đã được viết sẵn bằng Python chuẩn. Local Agent (Claude Code / Codex / Antigravity) có thể chạy trực tiếp hoặc mở rộng thêm (ví dụ: thêm loại biểu đồ mới hoặc kết nối font hệ thống).

## Local Tools & CLI Contract

### 1. `extract_color_dna.py`
Trích xuất bảng màu HEX chính xác và phân loại vai trò màu (`background`, `surface`, `text_primary`, `text_muted`, `accent`) bằng K-Means clustering.
```bash
python tools/scripts/extract_color_dna.py   --image workspace/reference_slides/ref1.png   --clusters 6   --out workspace/output/color_raw.json
```

### 2. `measure_text_fit.py`
Đo kích thước thực tế của text trên canvas 16:9 (`13.333 x 7.5 in`, tương đương `1920 x 1080 px` ở 144 DPI) để chặn lỗi tràn khung/vỡ dòng trước khi dựng slide.
```bash
python tools/scripts/measure_text_fit.py   --text "Doanh thu Q4 tăng 34% nhờ mở rộng phân khúc Enterprise"   --font-size 28   --box-width-pct 80   --box-height-pct 12
```

### 3. `render_styled_chart.py`
Vẽ biểu đồ đúng gu thẩm mỹ từ `style_dna.json` (tắt khung thừa, tô màu trung tính cho nền, chỉ dùng `accent` cho điểm/cột trọng tâm), xuất PNG 300 DPI nền trong suốt.
Hỗ trợ: `bar`, `horizontal_bar`, `line`, `stacked_bar`, `donut`.
```bash
python tools/scripts/render_styled_chart.py   --style-dna workspace/output/style_dna.json   --spec workspace/output/chart_spec.json   --out workspace/output/chart_1.png
```

### 4. `style_image_asset.py`
Cắt ảnh đúng tỷ lệ (center/smart focal crop), bo góc, áp bộ lọc màu (`natural`, `desaturated`, `monochrome`, `dark_scrim`, `brand_tint`) theo `style_dna.json`.
```bash
python tools/scripts/style_image_asset.py   --image workspace/raw_data/photo.jpg   --style-dna workspace/output/style_dna.json   --width 900 --height 600   --out workspace/output/photo_styled.png
```

### 5. `build_styled_pptx.py` (Cho Mode A — Precision PPTX-to-Canva)
Dựng file `.pptx` chuẩn xác từng phần tử từ `slide_composition.json` + `style_dna.json` (hỗ trợ text, shape, line, image, chart, table có highlight row/col, kpi_card).
```bash
python tools/scripts/build_styled_pptx.py   --style-dna workspace/output/style_dna.json   --composition workspace/output/slide_composition.json   --out workspace/output/generated_deck.pptx
```

### 6. `deck_cohesion_metrics.py` (Cho Stage 5 — Audit)
Đo định lượng tỷ lệ khoảng trắng (`whitespace_ratio`), tỷ lệ diện tích màu nhấn (`accent_coverage_pct`), và phát hiện vi phạm lề an toàn (`margin_violations`) trên ảnh preview.
```bash
python tools/scripts/deck_cohesion_metrics.py   --preview workspace/output/preview_v1.png   --style-dna workspace/output/style_dna.json   --out workspace/output/cohesion_metrics.json
```

### 7. `audit_conference_composition.py`
Kiểm tra `conference_pitch` trên JSON trước khi render và sau mỗi vòng patch: giới hạn 36 từ hiển thị/slide, cỡ chữ theo vai trò, tương phản chữ/nền và lề an toàn. Trả mã thoát `1` nếu có lỗi chí mạng; Stage 4 phải dừng để sửa.
```bash
python tools/scripts/audit_conference_composition.py --style-dna workspace/output/style_dna.json --composition workspace/output/slide_composition.json --out workspace/output/conference_audit.json
```
Ảnh, biểu đồ raster và lỗi sau import Canva vẫn phải được kiểm tra trên preview.

## Hướng dẫn mở rộng cho Local Agent

Nếu cần thêm loại biểu đồ mới (ví dụ: waterfall, scatter, slope chart), hãy bổ sung hàm vẽ tương ứng trong `render_styled_chart.py` và đảm bảo tuân thủ 3 nguyên tắc:
1. Không vẽ khung `top`/`right` spines.
2. Mọi chữ/nhãn đọc từ `style_dna["colors"]["text_primary"]` và `text_muted`.
3. Dữ liệu không trọng tâm dùng màu trung tính, chỉ dữ liệu trọng tâm dùng `accent`.

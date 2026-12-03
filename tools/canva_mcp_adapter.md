# Official Canva MCP Adapter Contract

Endpoint chính thức của Canva Remote MCP Server: `https://mcp.canva.com/mcp` (Streamable HTTP + OAuth 2.0).

## Thực tế kiến trúc của Canva MCP
Official Canva MCP KHÔNG cung cấp tool đặt từng text box/hình khối theo tọa độ `(x, y, w, h)` thuần túy. Thay vào đó, nó cung cấp các công cụ cấp cao: tạo thiết kế bằng AI, chỉnh sửa trực tiếp (in-place editing), upload asset, import thiết kế từ file/URL (PPTX/PDF), autofill Brand Template và export PNG/PDF/PPTX.

Do đó, harness sử dụng 2 chế độ thực thi:

---

## Mode A: Precision PPTX-to-Canva (Khuyên dùng cho slide dữ liệu/bảng biểu)

Dùng khi cần kiểm soát chính xác tuyệt đối typography, bảng biểu, vị trí biểu đồ và lề an toàn:

1. **Dựng PPTX chuẩn xác ở Local:**
   Chạy `python tools/scripts/build_styled_pptx.py` -> sinh `workspace/output/generated_deck.pptx`.
2. **Đẩy lên Canva thành Design chỉnh sửa được:**
   - Nếu có URL tạm (ví dụ: qua Cloudflare Tunnel / S3 presigned / GitHub raw tạm): gọi Canva MCP tool `import-design-from-url` với `file_url` trỏ tới `generated_deck.pptx` và `mime_type: "application/vnd.openxmlformats-officedocument.presentationml.presentation"`.
   - Nếu chạy thuần local không có public URL: dùng Canva Connect API `/v1/imports` (binary upload) hoặc mở trực tiếp `generated_deck.pptx` trong Canva để lấy `design_id`.
3. **Export Preview cho Stage 5 Audit:**
   - Gọi Canva MCP tool `export-design` (format `png`) trên `design_id` vừa tạo.
   - Tải ảnh preview về `workspace/output/preview_vN.png` và chạy `deck_cohesion_metrics.py` + `skill-aesthetic-critic`.

---

## Mode B: Canva MCP Native (Cho slide Visual/Editorial nhanh)

Dùng khi muốn tận dụng trực tiếp Canva AI + In-place Editing mà không qua PPTX:

1. **Tiền xử lý Asset ở Local:**
   - Chạy `style_image_asset.py` và `render_styled_chart.py` để mọi ảnh và biểu đồ đã mang sẵn đúng gu của `style_dna.json`.
   - Upload các file PNG kết quả lên Canva thông qua tool upload asset của Canva MCP để lấy `asset_id`.
2. **Sinh thiết kế đúng Taste:**
   - Gọi Canva MCP tool `generate-design` với prompt có cấu trúc trích từ `style_dna.json` (nêu rõ mã màu HEX nền/chữ/nhấn, archetype thẩm mỹ, tỷ lệ khoảng trắng, anti-patterns) và nội dung từ `content_plan.json` (Action Title + Takeaway).
3. **Tinh chỉnh In-Place & Kiểm định:**
   - Dùng tool xem nội dung/thumbnail của Canva MCP để kiểm tra trang vừa sinh.
   - Dùng in-place editing tool của Canva MCP để thay thế text/ảnh/biểu đồ chưa khớp gu.
   - Export PNG -> chạy Stage 5 Audit (`deck_cohesion_metrics.py` + `skill-aesthetic-critic`).

---

## Checklist Mapping Slot khi kết nối Canva MCP

Khi agent gọi `tools/list` từ `https://mcp.canva.com/mcp`, hãy ánh xạ tên tool thực tế vào các slot sau:
- `SLOT_IMPORT_PPTX` -> `import-design-from-url` (hoặc import job tương đương)
- `SLOT_UPLOAD_ASSET` -> `upload-asset-from-url` / asset upload tool
- `SLOT_GENERATE_DESIGN` -> `generate-design`
- `SLOT_GET_DESIGN_PAGES` -> `get-design-pages` / `get-design`
- `SLOT_EXPORT_PNG` -> `export-design` (format: `png`)
- `SLOT_AUTOFILL_TEMPLATE` -> `create-design-autofill-job` (chỉ dùng nếu tài khoản là Canva Pro/Enterprise có Brand Template)

# Rule 05: Strict JSON Handoff & Tool Discipline

Mục tiêu: Loại bỏ ảo giác tham số khi chuyển giao giữa các bước phân tích và khi gọi tool.

## Ràng buộc bắt buộc
1. **Không truyền mô tả cảm tính sang bước render:** Cấm các chỉ dẫn mơ hồ như *"đặt ở góc trên bên phải"*, *"chữ to vừa phải"*, *"màu xanh nhạt đẹp mắt"*. Mọi phần tử trong `slide_composition.json` phải có tọa độ chuẩn hóa `(x, y, w, h)` theo phần trăm canvas `0.0 - 100.0` (hoặc inch chuẩn 16:9 `13.333 x 7.5`), mã màu `#RRGGBB` chính xác, và cỡ chữ `pt` cụ thể.
2. **Validate Schema trước khi chuyển bước:**
   - Kết thúc Stage 1 -> ghi `workspace/output/style_dna.json` khớp `schemas/style_dna.schema.json`.
   - Kết thúc Stage 2 -> ghi `workspace/output/content_plan.json` khớp `schemas/content_plan.schema.json`.
   - Kết thúc Stage 3 -> ghi `workspace/output/slide_composition.json` khớp `schemas/slide_composition.schema.json`.
   - Nếu Audit < 80 -> ghi `workspace/output/patch_ops.json` khớp `schemas/patch_ops.schema.json`.
3. **Bắt buộc dùng Local Tool cho tác vụ định lượng:**
   - Lấy mã màu HEX -> `extract_color_dna.py`.
   - Kiểm tra tràn chữ -> `measure_text_fit.py`.
   - Vẽ biểu đồ -> `render_styled_chart.py`.
   - Cắt/lọc ảnh -> `style_image_asset.py`.
   - Kiểm tra độ thoáng & vi phạm lề -> `deck_cohesion_metrics.py`.

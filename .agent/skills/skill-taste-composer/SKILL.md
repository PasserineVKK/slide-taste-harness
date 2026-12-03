---
name: skill-taste-composer
description: Sáng tạo bố cục mới phù hợp với content_plan.json nhưng giữ chặt gu thẩm mỹ, độ thoáng và ngữ pháp thiết kế từ style_dna.json, xuất ra slide_composition.json.
---

# Skill: Taste Composer (Stage 3)

## Mục tiêu
Đóng vai Art Director: thiết kế bố cục mới cho nội dung mới, **không rập khuôn vị trí của slide mẫu**, nhưng đảm bảo độ thoáng, nhịp điệu, căn lề và phân cấp thị giác hoàn toàn đồng bộ với `style_dna.json`.

## Quy trình thực thi
1. **Chọn Archetype bố cục theo nội dung & gu:**
   - 1 Chart lớn + Insight -> `split_60_40` hoặc `top_title_hero_chart_bottom_kpis`
   - Bảng so sánh + Kết luận -> `header_takeaway_full_table`
   - 3-4 ý chiến lược -> `editorial_columns` hoặc `bento_grid` (tùy `layout_grammar.grouping_style` trong `style_dna.json`)
   - Storytelling + Ảnh -> `asymmetric_image_text` (tôn trọng `image_direction.style`)
2. **Định tọa độ chuẩn hóa (Canvas 16:9: 100 x 100 đơn vị %):**
   - Tôn trọng lề an toàn (`margin_x >= 5`, `margin_y >= 6`).
   - Toàn bộ phần tử căn theo hệ lưới 12 cột để tránh lệch trục.
   - Duy trì khoảng trắng tối thiểu khớp `style_dna.json`.
3. **Kiểm tra độ vừa chữ bắt buộc:**
   Với từng khối text chính, chạy:
   ```bash
   python tools/scripts/measure_text_fit.py --text "<content>" --font-size <pt> --box-width-pct <w> --box-height-pct <h>
   ```
   Nếu `fits == false` và `overflow_ratio > 0.15`, rút gọn text trong `slide_composition.json` và đo lại cho đến khi vừa đẹp.
4. **Khóa thuộc tính Asset:**
   - Với mọi phần tử loại `chart`: đính kèm payload dữ liệu để `render_styled_chart.py` vẽ PNG độ phân giải cao.
   - Với mọi phần tử loại `image`: khai báo đường dẫn ảnh gốc và tỷ lệ khung để `style_image_asset.py` xử lý trước.
5. **Xuất kết quả:**
   Ghi file `workspace/output/slide_composition.json` tuân thủ `schemas/slide_composition.schema.json`.

---
name: skill-taste-composer
description: Sáng tạo bố cục mới phù hợp với content_plan.json nhưng giữ chặt gu thẩm mỹ, độ thoáng và ngữ pháp thiết kế từ style_dna.json, xuất ra slide_composition.json.
---

# Skill: Taste Composer (Stage 3)

## Mục tiêu
Đóng vai Art Director: thiết kế bố cục mới cho nội dung mới, **không rập khuôn vị trí của slide mẫu**, nhưng đảm bảo độ thoáng, nhịp điệu, căn lề và phân cấp thị giác hoàn toàn đồng bộ với `style_dna.json`.

## Quy trình thực thi
1. **Định tuyến Bố cục theo Ngữ nghĩa & Giải trình bắt buộc (Rule 02 mục 7):**
   - Dựa vào `comparison_intent` và `blocks[]` chính của từng slide trong `content_plan.json` để chọn `archetype_id` phù hợp từ `layout_catalog` trong `style_dna.json` (tuyệt đối **không** xoay vòng tuần tự theo thứ tự `ref_slide[i]`, và không dùng archetype có `forbidden_for` chứa loại dữ liệu của slide).
   - **Layout Diversity Cap:** Không dùng cùng một `layout_archetype` quá **2 slide liên tiếp** (slide thứ 3 phải đổi sang biến thể bố cục khác phù hợp ngữ nghĩa).
   - **Ưu tiên Timeline / Process:** Với nội dung có thứ tự bước (`Run 1 -> Run 2`, `Observe -> Prompt -> Listen`), ưu tiên dùng archetype Timeline/Process của mẫu thay vì tách thành 3 ô hộp rời.
   - **No Decorative Alternation:** Không tô màu nền đậm xen kẽ giữa các mục ngang hàng; chỉ dùng màu `accent` cho tối đa 1 mục trọng tâm nhất, hoặc giữ đồng nhất màu nền.
   - **Signature Motifs (>= 2):** Bắt buộc đưa **ít nhất 2 motif** từ `style_dna.json["signature_motifs"]` vào thiết kế deck và liệt kê trong mảng `applied_motifs[]` ở root của `slide_composition.json`.
   - Nếu `layout_catalog` thiếu archetype phù hợp (ví dụ dữ liệu là biểu đồ nhưng mẫu chỉ có Cover/Hypothesis/Table): tự tổng hợp bố cục mới (ví dụ `synthesized_chart_hero`) từ các thành phần nguyên tử của `style_dna.json`:
     - 1 Chart lớn + Insight -> `split_60_40` / `synthesized_chart_hero` hoặc `top_title_hero_chart_bottom_kpis`
     - Bảng so sánh + Kết luận -> `header_takeaway_full_table`
     - 3-4 ý chiến lược -> `editorial_columns` hoặc `bento_grid` (tùy `layout_grammar.grouping_style` trong `style_dna.json`)
     - Storytelling + Ảnh -> `asymmetric_image_text` (tôn trọng `image_direction.style`)
   - **Bắt buộc giải trình trước khi sinh `elements[]`:** Mỗi slide trong `slide_composition.json` PHẢI khai báo trường `layout_selection_rationale`:
     ```json
     {
       "slide_id": "slide_02",
       "layout_archetype": "synthesized_chart_hero",
       "layout_selection_rationale": "Dữ liệu là chuỗi xu hướng 6 quý (intent: trend). Bộ mẫu không có archetype cho chart nên tự dựng bố cục chart_hero theo style_dna, bỏ qua mẫu B (hypothesis) để tránh sai ngữ nghĩa."
     }
     ```
2. **Định tọa độ chuẩn hóa (Canvas 16:9: 100 x 100 đơn vị %) & Master Chrome (Rule 06):**
   - Tôn trọng lề an toàn (`margin_x >= 5`, `margin_y >= 6`) và chừa trống dải Header (`y_pct: 2.5%–5.5%`) cùng dải Footer/Số trang (`y_pct: 93.5%–97.0%`).
   - **Cấm tuyệt đối** thêm element `header`, `footer`, hoặc `slide_number` vào mảng `elements[]` từng slide; thay vào đó khai báo 1 lần tại `deck_chrome` ở root và gắn `slide_role` + `section_name` cho mỗi slide.
   - Với trang `toc` (`slide_role: "toc"`), dùng đúng `layout_grammar`, cặp font, khoảng trắng và màu `accent` cho số thứ tự (`01`, `02`, `03`...) từ `style_dna.json`.
   - Toàn bộ phần tử căn theo hệ lưới 12 cột để tránh lệch trục.
   - Duy trì khoảng trắng tối thiểu khớp `style_dna.json` và ngưỡng `ux_mode`.
3. **Kiểm tra độ vừa chữ bắt buộc:**
   Với từng khối text chính, chạy:
   ```bash
   python tools/scripts/measure_text_fit.py --text "<content>" --font-size <pt> --box-width-pct <w> --box-height-pct <h>
   ```
   Nếu `fits == false` và `overflow_ratio > 0.15`, rút gọn text trong `slide_composition.json` và đo lại cho đến khi vừa đẹp.
   Với `conference_pitch`, khai báo `style.text_role` (`title`, `section`, `body`, `caption`, `source`, `axis_label`, `kpi_value`) và `style.font_size_pt` cho từng text block; giữ title >= 32pt, section >= 24pt, body >= 18pt, caption/source/axis >= 12pt. Chạy `audit_conference_composition.py` sau khi xuất JSON và sửa mọi lỗi trước khi render.
4. **Khóa thuộc tính Asset:**
   - Với mọi phần tử loại `chart`: đính kèm payload dữ liệu để `render_styled_chart.py` vẽ PNG độ phân giải cao.
   - Với mọi phần tử loại `image`: khai báo đường dẫn ảnh gốc và tỷ lệ khung để `style_image_asset.py` xử lý trước.
5. **Xuất kết quả:**
   Ghi file `workspace/output/slide_composition.json` tuân thủ `schemas/slide_composition.schema.json`.

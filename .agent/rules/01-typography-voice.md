# Rule 01: Typography Voice & Hierarchy Lock

Mục tiêu: Giữ đúng "chất giọng chữ" (typography voice) và tương phản thị giác của slide mẫu mà không ép vị trí cứng nhắc.

## Ràng buộc bắt buộc
1. **Khóa cặp Font (Font Pairing):** Chỉ sử dụng `heading_font` và `body_font` đã trích xuất trong `style_dna.json`. Nếu font gốc không có trên máy local khi chạy Mode A, chỉ dùng `fallback_font` cùng nhóm (Geometric Sans / Neo-Grotesque / Serif) đã khai báo trong `style_dna.json`.
2. **Khóa tỷ lệ tương phản (Scale Ratio):** Duy trì tỷ lệ kích thước giữa Title / Section Header / Body / Caption như slide mẫu (ví dụ: nếu mẫu dùng kiểu Editorial có Title 44pt đi với Body 13pt, tuyệt đối không làm phẳng thành Title 26pt và Body 18pt).
3. **Ngưỡng chữ tối thiểu (Floor Guardrail):**
   - Body text trên slide 16:9 tuyệt đối không nhỏ hơn `12pt`.
   - Footnote / Source / Axis label không nhỏ hơn `9.5pt`.
   - Với `conference_pitch`, áp dụng ngưỡng cao hơn của Rule 00: title >= 32pt, section >= 24pt, body/table/KPI label >= 18pt, caption/source/axis >= 12pt, KPI số >= 28pt. Nếu không vừa, rút chữ hoặc chia slide.
4. **Quy tắc xử lý tràn chữ (Anti-Shrink Rule):**
   - Bắt buộc kiểm tra độ vừa khung bằng `tools/scripts/measure_text_fit.py`.
   - Nếu text vượt quá 15% sức chứa khung, **CẤM** tự động thu nhỏ font dưới ngưỡng. Bắt buộc viết lại/rút gọn nội dung (distill copy) để giữ đúng nhịp thở và mật độ chữ của slide mẫu.
5. **Giữ đúng thói quen định dạng:** Tuân thủ `title_casing` (Sentence case / UPPERCASE / Title Case), `letter_spacing` và `alignment_bias` (ví dụ: luôn căn trái toàn bộ thay vì căn giữa tùy tiện).

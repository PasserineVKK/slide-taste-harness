---
name: skill-aesthetic-critic
description: Đánh giá độ đồng bộ phong cách (Deck Cohesion Score) giữa slide mới và slide mẫu theo 4 trục, xuất patch_ops.json nếu điểm < 80/100.
---

# Skill: Aesthetic Critic (Stage 5)

## Mục tiêu
Trả lời câu hỏi khắt khe: *"Nếu ghép slide này vào chung bộ với slide mẫu, một designer khó tính có nhận ra sự lệch tông không?"*

## Quy trình kiểm định
1. **Chạy công cụ đo định lượng:**
   ```bash
   python tools/scripts/deck_cohesion_metrics.py      --preview workspace/output/preview_v1.png      --style-dna workspace/output/style_dna.json      --out workspace/output/cohesion_metrics.json
   ```
   Với `conference_pitch`, chạy thêm `python tools/scripts/audit_conference_composition.py --style-dna workspace/output/style_dna.json --composition workspace/output/slide_composition.json --out workspace/output/conference_audit.json`.
2. **Kiểm tra ngưỡng `ux_mode` theo Rule 00 (`.agent/rules/00-ux-readability-guardrails.md`):**
   - Đọc `ux_mode` (`reading_deck` | `conference_pitch` | `strict_reference`) trong `workspace/output/style_dna.json`.
   - Với `reading_deck` hoặc `conference_pitch`, kiểm tra toàn bộ ma trận ngưỡng ở mục 2 của `00-ux-readability-guardrails.md`:
     - `contrast_ratio < 4.5` (normal text) hoặc `< 3.0` (large text / chart) -> ghi thẳng vào `critical_violations`.
     - `word_count > max_words` (`> 120` với `reading_deck`, `> 36` với `conference_pitch`) -> ghi thẳng vào `critical_violations`.
     - `font_size_pt < min_body_pt` (`< 12pt` với `reading_deck`, `< 18pt` với `conference_pitch`), hoặc `title_pt < min_title_pt` (`< 24pt` / `< 32pt`), hoặc `caption_pt < min_caption_pt` (`< 9.5pt` / `< 12pt`) -> ghi thẳng vào `critical_violations`.
     - `whitespace_ratio < min_whitespace` (`< 0.30` với `reading_deck`, `< 0.35` với `conference_pitch` trong `cohesion_metrics.json`) -> ghi thẳng vào `critical_violations`.
     - Dùng `ALL CAPS` quá số từ cho phép (`> 6` từ với `reading_deck`, `> 4` từ với `conference_pitch`) hoặc phân biệt dữ liệu chỉ bằng màu -> ghi thẳng vào `critical_violations`.
   - Với `strict_reference`: giữ nguyên tỷ lệ và mật độ từ `style_dna.json`; chỉ cảnh báo nếu tương phản chữ thường `< 3.0:1`, vẫn chặn tuyệt đối lỗi tràn lề hoặc đè chữ.
   - **Peer-Item Demotion Violation (Lỗi chí mạng — `.agent/rules/02-layout-grammar.md` mục 6):** Phát hiện các mục dữ liệu cùng cấp bậc (ví dụ: `Group 1–4`, `Step 1–4`) bị trình bày bằng 2 kiểu hình thái khác nhau (một nửa nằm trong card, nửa còn lại bị nhồi thành đoạn văn thường) -> **FAIL bắt buộc** (ghi thẳng vào `critical_violations`), xuất `patch_ops.json` yêu cầu đổi sang bố cục $N$-card đồng nhất (`2x2` hoặc `4` hàng gọn).
   - **Peer-Item Promotion Violation (Lỗi chí mạng — `.agent/rules/02-layout-grammar.md` mục 6.4):** Phát hiện mục đầu tiên trong danh sách $N$ ý ngang hàng bị tách ra phóng to làm tiêu đề slide, khiến số lượng phần tử thân bài chỉ còn $N-1$ -> **FAIL bắt buộc** (ghi thẳng vào `critical_violations`), xuất `patch_ops.json` yêu cầu khôi phục đủ $N$ phần tử ngang hàng và tách riêng một Umbrella Title (hoặc chuyển sang bố cục không tiêu đề).
   - **Semantic Layout Mismatch (Lỗi chí mạng — `.agent/rules/02-layout-grammar.md` mục 7):** Phát hiện nội dung bị ép vào bố cục sai chức năng ngữ nghĩa (ví dụ: dữ liệu biểu đồ/số liệu bị nhồi vào bố cục Hypothesis/Quote, hoặc danh sách dài bị ép vào bố cục Title) do lặp tuần tự theo thứ tự slide mẫu -> **FAIL bắt buộc** (ghi thẳng vào `critical_violations`), xuất `patch_ops.json` yêu cầu đổi sang `layout_archetype` đúng chức năng hoặc tự tổng hợp bố cục mới từ `style_dna.json`.
   - **Layout Monotony Violation:** Có từ 3 slide nội dung liên tiếp trở lên dùng chung 1 `layout_archetype`, HOẶC bỏ qua archetype/motif phù hợp với `content_structure_type` (ví dụ tách `process_steps` thành 3 hộp rời thay vì Timeline) $\rightarrow$ **FAIL**, bắt buộc đổi sang archetype/motif phù hợp với `content_structure_type`.
   - **Decorative Color Alternation Violation:** Tô màu nền đậm xen kẽ (`[Đậm]-[Nhạt]-[Đậm]`) giữa các mục ngang hàng không có lý do phân cấp $\rightarrow$ **FAIL**, bắt buộc đồng nhất màu nền hoặc chỉ highlight 1 mục trọng tâm.
   - **Content Dilution / Forced Symmetry Violation:** Có từ 2 slide trở lên trùng lặp cùng một ý cốt lõi, hoặc > 70% số slide trong deck đều bị ép về đúng 3 ô chữ nhật giống nhau $\rightarrow$ **FAIL**, yêu cầu gộp ý và đổi cấu trúc hiển thị.
   - **Oversized Empty Box Violation:** Khung card có diện tích trống thừa quá lớn so với 1 dòng text (chiều cao box > `2.2x` chiều cao thực tế của text bên trong) $\rightarrow$ **FAIL**, xuất `patch_ops.json` thu gọn chiều cao box về khoảng `1.4x–2.2x` chiều cao text.
   - **Missing Signature Motifs (Lỗi chí mạng):** `slide_composition.json` sử dụng `< 2` motif trong `style_dna.json["layout_grammar"]["signature_motifs"]` -> **FAIL bắt buộc**, yêu cầu bổ sung ít nhất 2 motif đặc trưng của mẫu vào bố cục.

3. **Chấm điểm theo Rubric 100 điểm (4 trục x 25 điểm):**
   - **Typography & Mật độ chữ (25đ):** Đúng cặp font/tỷ lệ tương phản? Có bị nhồi chữ, vỡ dòng xấu, hay vi phạm cỡ chữ/tổng số từ theo `ux_mode` không?
   - **Nhịp điệu bố cục & Khoảng trắng (25đ):** Có đạt tỷ lệ khoảng trắng mục tiêu (và ngưỡng sàn của `ux_mode`) trong `cohesion_metrics.json`? Các phần tử có thẳng trục lưới và không chạm mép an toàn không?
   - **Màu sắc & Xử lý ảnh (25đ):** Đúng vai trò màu nền/chữ/nhấn và tương phản WCAG? Màu nhấn có bị lạm dụng (> 15% diện tích) không? Ảnh có đúng kiểu bo góc/overlay/cắt không?
   - **Tính mục đích của dữ liệu (25đ):** Action Title có nói rõ kết luận không? Biểu đồ/bảng có làm nổi bật đúng trọng tâm (không chỉ bằng màu) và đọc hiểu được trong 3 giây không?

4. **Ra quyết định:**
   Đối chiếu từng ảnh preview với JSON và xem ở kích thước trình chiếu; kiểm tra chữ nằm trong ảnh/chart raster, tương phản cục bộ trên ảnh, chữ bị cắt sau import Canva và mức đọc được từ xa. Các mục này không được validator JSON xác nhận.
   - **PASS:** Tổng điểm `>= 80` VÀ không có lỗi chí mạng (`critical_violations == []`). Dừng vòng lặp và bàn giao kết quả + link/file Canva.
   - **PATCH (Tối đa 3 vòng):** Nếu tổng điểm `< 80` hoặc có lỗi chí mạng (tràn lề, đè chữ, sai màu nền, hoặc vi phạm ngưỡng `ux_mode`), sinh file `workspace/output/patch_ops.json` tuân thủ `schemas/patch_ops.schema.json` chứa các thao tác sửa cục bộ (rút gọn text, tăng margin, nâng cỡ chữ, chỉnh màu đạt contrast >= 4.5:1, chỉnh vị trí) để quay lại cập nhật `slide_composition.json` và render lại.

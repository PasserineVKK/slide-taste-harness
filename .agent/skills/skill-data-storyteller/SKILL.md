---
name: skill-data-storyteller
description: Chuyển hóa dữ liệu thô, phức tạp thành cấu trúc nội dung slide có mục đích rõ ràng (Action Title, Comparison Intent, Data Selection) thành content_plan.json.
---

# Skill: Data Storyteller (Stage 2)

## Mục tiêu
Biến dữ liệu phức tạp, nhiều nhiễu thành một câu chuyện ngắn gọn, có mục đích truyền đạt rõ ràng trong 3 giây trước khi nghĩ đến việc vẽ layout.

## Quy trình thực thi
1. **Đọc & Lọc dữ liệu thô:**
   - Đọc dữ liệu từ `workspace/raw_data/` hoặc từ yêu cầu người dùng.
   - Xác định câu hỏi kinh doanh/trình bày cốt lõi mà người xem cần câu trả lời.
2. **Quy tắc Auto-TOC & Phân vai trò slide (Rule 06):**
   - Gắn rõ `slide_role` (`"cover" | "toc" | "section_divider" | "content" | "closing"`) và `section_name` cho từng slide trong `slides[]`.
   - **Điều kiện tự động sinh Table of Contents (TOC):** Nếu deck có từ **5 slide nội dung trở lên** HOẶC có từ **2 phần (`section_name`) trở lên**, **BẮT BUỘC** chèn thêm 1 slide `slide_role: "toc"` (Mục lục / Agenda) ngay sau slide bìa (`cover`), **kể cả khi slide mẫu không có trang TOC** (trừ khi người dùng chỉ yêu cầu 1–3 slide lẻ hoặc ghi rõ "không cần mục lục").
3. **Chốt cấu trúc mỗi slide:**
   - **Action Title:** Viết 1 câu kết luận mang thông tin cụ thể (tối đa 12-15 từ).
   - **Key Takeaway / So-what:** 1 câu giải thích ý nghĩa hoặc hành động tiếp theo.
   - **Comparison Intent:** Chọn đúng 1 ý định chính (`trend`, `comparison`, `composition`, `distribution`, `ranking`, `matrix_tradeoff`, `narrative_only`).
4. **Biến đổi dữ liệu theo ý định (Data Distillation):**
   - Nếu cần biểu đồ: chọn đúng loại (`bar`, `horizontal_bar`, `line`, `stacked_bar`, `donut`), chỉ giữ tối đa 5-7 điểm dữ liệu tiêu biểu, chỉ định rõ `highlight_series` hoặc `highlight_label` để tô màu `accent`.
   - Nếu cần bảng: rút gọn tối đa 5 cột x 6 hàng, chỉ định `highlight_row` hoặc `highlight_col`.
   - Nếu có số liệu tổng quan: tách tối đa 3 chỉ số KPI Callout (giá trị ngắn + nhãn + delta nếu có).
   - Nếu dữ liệu quá dày cho 1 slide: chủ động chia thành nhiều slide trong mảng `slides[]` thay vì nhồi nhét.
   - Với `conference_pitch`, tính cả tiêu đề, nhãn và ô bảng trong giới hạn 36 từ hiển thị/slide. Ưu tiên một thông điệp chính và một hình/biểu đồ trọng tâm; chuyển chi tiết sang slide tiếp theo hoặc tài liệu kèm theo.

### Xử lý trường hợp dữ liệu đầu vào thiếu Title / Summary
Khi người dùng chỉ cung cấp danh sách $N$ ý ngang hàng mà không có tiêu đề:
- **Ưu tiên 1 — Tổng hợp tiêu đề bao quát (Synthesize Umbrella Title):** Tự viết 1 `action_title` ngắn gọn, khách quan bao trùm **tất cả $N$ ý** (không thêm dữ kiện bịa đặt), đồng thời giữ nguyên đủ cả $N$ ý trong `blocks[]`.
- **Ưu tiên 2 — Bố cục không tiêu đề (Titleless Equal Grid):** Nếu $N$ ý quá độc lập không thể gom thành 1 câu bao quát mà không làm sai lệch nghĩa, để `action_title: ""` (chỉ giữ `kicker` hoặc tên section nếu có) và trình bày cả $N$ ý ngang hàng trên toàn vùng nội dung.

5. **Xuất kết quả:**
   Ghi file `workspace/output/content_plan.json` tuân thủ `schemas/content_plan.schema.json`.

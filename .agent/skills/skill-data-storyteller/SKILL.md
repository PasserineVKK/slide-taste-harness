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
2. **Chốt cấu trúc mỗi slide:**
   - **Action Title:** Viết 1 câu kết luận mang thông tin cụ thể (tối đa 12-15 từ).
   - **Key Takeaway / So-what:** 1 câu giải thích ý nghĩa hoặc hành động tiếp theo.
   - **Comparison Intent:** Chọn đúng 1 ý định chính (`trend`, `comparison`, `composition`, `distribution`, `ranking`, `matrix_tradeoff`, `narrative_only`).
3. **Biến đổi dữ liệu theo ý định (Data Distillation):**
   - Nếu cần biểu đồ: chọn đúng loại (`bar`, `horizontal_bar`, `line`, `stacked_bar`, `donut`), chỉ giữ tối đa 5-7 điểm dữ liệu tiêu biểu, chỉ định rõ `highlight_series` hoặc `highlight_label` để tô màu `accent`.
   - Nếu cần bảng: rút gọn tối đa 5 cột x 6 hàng, chỉ định `highlight_row` hoặc `highlight_col`.
   - Nếu có số liệu tổng quan: tách tối đa 3 chỉ số KPI Callout (giá trị ngắn + nhãn + delta nếu có).
   - Nếu dữ liệu quá dày cho 1 slide: chủ động chia thành nhiều slide trong mảng `slides[]` thay vì nhồi nhét.
4. **Xuất kết quả:**
   Ghi file `workspace/output/content_plan.json` tuân thủ `schemas/content_plan.schema.json`.

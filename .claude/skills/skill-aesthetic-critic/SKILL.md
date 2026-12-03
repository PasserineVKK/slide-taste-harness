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
2. **Chấm điểm theo Rubric 100 điểm (4 trục x 25 điểm):**
   - **Typography & Mật độ chữ (25đ):** Đúng cặp font/tỷ lệ tương phản? Có bị nhồi chữ, vỡ dòng xấu, hay cỡ chữ nhỏ hơn 12pt không?
   - **Nhịp điệu bố cục & Khoảng trắng (25đ):** Có đạt tỷ lệ khoảng trắng mục tiêu trong `cohesion_metrics.json`? Các phần tử có thẳng trục lưới và không chạm mép an toàn không?
   - **Màu sắc & Xử lý ảnh (25đ):** Đúng vai trò màu nền/chữ/nhấn? Màu nhấn có bị lạm dụng (> 15% diện tích) không? Ảnh có đúng kiểu bo góc/overlay/cắt không?
   - **Tính mục đích của dữ liệu (25đ):** Action Title có nói rõ kết luận không? Biểu đồ/bảng có làm nổi bật đúng trọng tâm và đọc hiểu được trong 3 giây không?

3. **Ra quyết định:**
   - **PASS:** Tổng điểm `>= 80` VÀ không có lỗi chí mạng (`critical_violations == []`). Dừng vòng lặp và bàn giao kết quả + link/file Canva.
   - **PATCH (Tối đa 3 vòng):** Nếu tổng điểm `< 80` hoặc có lỗi chí mạng (tràn lề, đè chữ, sai màu nền), sinh file `workspace/output/patch_ops.json` tuân thủ `schemas/patch_ops.schema.json` chứa các thao tác sửa cục bộ (rút gọn text, tăng margin, đổi màu highlight, chỉnh vị trí) để quay lại cập nhật `slide_composition.json` và render lại.

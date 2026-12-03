---
description: Trích xuất Design DNA từ slide mẫu, xử lý dữ liệu có mục đích, dựng slide đồng bộ gu thẩm mỹ (>=80%) và đẩy lên Canva MCP.
---

# Workflow: Mimic Slide Taste (`/mimic-slide-taste`)

1. Đọc `SYSTEM_PROMPT.md` và toàn bộ 7 file trong `.agent/rules/` (`00-ux-readability-guardrails.md` đến `06-deck-structure-and-chrome.md`).
2. **Stage 0 (Pre-Flight):** Xác định `ux_mode` từ yêu cầu; nếu không nêu rõ, dùng `conference_pitch`. Chỉ hỏi khi yêu cầu slide đọc và slide chiếu mâu thuẫn.
3. Kiểm tra danh sách ảnh trong `workspace/reference_slides/` và dữ liệu trong `workspace/raw_data/`.
4. **Stage 1:** Kích hoạt `.agent/skills/skill-style-dna-extractor/SKILL.md`. Chạy `tools/scripts/extract_color_dna.py` trên từng slide mẫu và tổng hợp thành `workspace/output/style_dna.json` (kèm trường `ux_mode` và áp dụng quy tắc xử lý xung đột của Rule 00).
5. **Stage 2:** Kích hoạt `.agent/skills/skill-data-storyteller/SKILL.md`. Phân tích dữ liệu thô, chốt Action Title + Comparison Intent, áp dụng quy tắc Auto-TOC (`slide_role: "toc"`) theo Rule 06 nếu deck `>= 5` slide hoặc `>= 2` section, và xuất `workspace/output/content_plan.json`.
6. **Stage 3:** Kích hoạt `.agent/skills/skill-taste-composer/SKILL.md`. Tự sáng tạo bố cục mới đúng gu `style_dna.json` và ngưỡng `ux_mode`, khai báo `deck_chrome` tập trung (không vẽ tay header/footer/số trang vào `elements[]`), chạy `tools/scripts/measure_text_fit.py` kiểm tra độ vừa text, và xuất `workspace/output/slide_composition.json`. Với `conference_pitch`, chạy `audit_conference_composition.py`; chỉ qua Stage 4 khi hết lỗi chí mạng.
7. **Stage 4:** Chạy `render_styled_chart.py` / `style_image_asset.py` cho các asset cần thiết. Thực thi Mode A (`build_styled_pptx.py` -> Canva MCP import) hoặc Mode B (Canva MCP native) theo `tools/canva_mcp_adapter.md`, sau đó export preview PNG.
8. **Stage 5:** Kích hoạt `.agent/skills/skill-aesthetic-critic/SKILL.md` và chạy `tools/scripts/deck_cohesion_metrics.py`. Kiểm tra preview thật ở kích thước trình chiếu; với `conference_pitch` chạy lại `audit_conference_composition.py` sau mỗi patch. Nếu điểm < 80/100 hoặc có lỗi chí mạng, sinh `workspace/output/patch_ops.json`, cập nhật cục bộ và lặp lại (tối đa 3 vòng).

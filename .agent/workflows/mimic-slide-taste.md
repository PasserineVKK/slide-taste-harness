---
description: Trích xuất Design DNA từ slide mẫu, xử lý dữ liệu có mục đích, dựng slide đồng bộ gu thẩm mỹ (>=80%) và đẩy lên Canva MCP.
---

# Workflow: Mimic Slide Taste (`/mimic-slide-taste`)

1. Kiểm tra danh sách ảnh trong `workspace/reference_slides/` và dữ liệu trong `workspace/raw_data/`.
2. Đọc `SYSTEM_PROMPT.md` và toàn bộ 5 file trong `.agent/rules/`.
3. **Stage 1:** Kích hoạt `.agent/skills/skill-style-dna-extractor/SKILL.md`. Chạy `tools/scripts/extract_color_dna.py` trên từng slide mẫu và tổng hợp thành `workspace/output/style_dna.json`.
4. **Stage 2:** Kích hoạt `.agent/skills/skill-data-storyteller/SKILL.md`. Phân tích dữ liệu thô, chốt Action Title + Comparison Intent và xuất `workspace/output/content_plan.json`.
5. **Stage 3:** Kích hoạt `.agent/skills/skill-taste-composer/SKILL.md`. Tự sáng tạo bố cục mới đúng gu `style_dna.json`, chạy `tools/scripts/measure_text_fit.py` kiểm tra độ vừa text, và xuất `workspace/output/slide_composition.json`.
6. **Stage 4:** Chạy `render_styled_chart.py` / `style_image_asset.py` cho các asset cần thiết. Thực thi Mode A (`build_styled_pptx.py` -> Canva MCP import) hoặc Mode B (Canva MCP native) theo `tools/canva_mcp_adapter.md`, sau đó export preview PNG.
7. **Stage 5:** Kích hoạt `.agent/skills/skill-aesthetic-critic/SKILL.md` và chạy `tools/scripts/deck_cohesion_metrics.py`. Nếu điểm < 80/100, sinh `workspace/output/patch_ops.json`, cập nhật cục bộ và lặp lại (tối đa 3 vòng).

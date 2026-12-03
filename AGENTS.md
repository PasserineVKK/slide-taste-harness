# AGENTS.md — OpenAI Codex Entry Point

Dự án này là **Slide Taste Harness** phục vụ Taste-Driven Slide Generation (học gu thẩm mỹ từ slide mẫu và tự sáng tạo bố cục mới cho dữ liệu phức tạp).

## Quy trình bắt buộc cho Codex Agent
1. Đọc `SYSTEM_PROMPT.md` để nắm toàn bộ pipeline (gồm **Stage 0: Pre-Flight Mode Selection** + 5 giai đoạn) và 2 chế độ thực thi (Mode A: Precision PPTX-to-Canva, Mode B: Canva MCP Native).
2. Tuân thủ nghiêm ngặt 7 rule trong `.agent/rules/00-*.md` đến `06-*.md` (ưu tiên cao nhất là `00-ux-readability-guardrails.md` với Pre-Flight Gate hỏi `ux_mode` trước khi chạy tool, và `06-deck-structure-and-chrome.md` cho Auto-TOC + `deck_chrome`).
3. Thực thi lần lượt 4 skill trong `.agent/skills/`:
   - Stage 1: `skill-style-dna-extractor`
   - Stage 2: `skill-data-storyteller`
   - Stage 3: `skill-taste-composer`
   - Stage 5: `skill-aesthetic-critic`
4. Luôn validate mọi tệp JSON trung gian theo schema trong `schemas/`.
5. Chạy các script Python tại `tools/scripts/` bằng shell tool thay vì đoán màu HEX, đoán độ vừa chữ hay tự vẽ chart thô. Xem chi tiết CLI tại `tools/LOCAL_AGENT_BUILD_GUIDE.md` và mapping Canva MCP tại `tools/canva_mcp_adapter.md`.

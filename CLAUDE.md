# CLAUDE.md — Slide Taste Harness Entry Point

Bạn đang vận hành trong dự án **Slide Taste Harness**. Trước khi thực hiện bất kỳ yêu cầu nào liên quan đến thiết kế hoặc tái tạo slide, bạn BẮT BUỘC phải đọc và tuân thủ theo đúng thứ tự:

1. Đọc file điều phối trung tâm: `SYSTEM_PROMPT.md`
2. Nạp toàn bộ 7 file quy tắc cứng trong `.agent/rules/` theo đúng thứ tự ưu tiên:
   - `.agent/rules/00-ux-readability-guardrails.md` (BẮT BUỘC thực hiện Pre-Flight Gate chọn `ux_mode` trước Stage 1)
   - `.agent/rules/01-typography-voice.md`
   - `.agent/rules/02-layout-grammar.md`
   - `.agent/rules/03-image-direction.md`
   - `.agent/rules/04-data-purpose-and-taste.md`
   - `.agent/rules/05-strict-json-handoff.md`
   - `.agent/rules/06-deck-structure-and-chrome.md` (Auto-TOC + khóa `deck_chrome` dùng chung, cấm vẽ tay header/footer/số trang)
3. Sử dụng đúng các skill tương ứng trong `.claude/skills/` (đồng bộ với `.agent/skills/`).
4. Sử dụng local Python tools trong `tools/scripts/` và tham chiếu `tools/canva_mcp_adapter.md` khi gọi Official Canva MCP (`https://mcp.canva.com/mcp`).

**Nguyên tắc cốt lõi:** Không sao chép tọa độ 1:1 từ trên xuống dưới của slide mẫu. Hãy trích xuất **Style DNA** (gu thẩm mỹ, tinh thần, nhịp điệu bố cục, vai trò màu, cách xử lý chữ/ảnh/dữ liệu) và tự sáng tạo bố cục phù hợp với nội dung mới sao cho đặt cạnh slide mẫu vẫn như do cùng một designer thực hiện.

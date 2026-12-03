# Rule 00: UX, Readability & Accessibility Guardrails (Pre-Flight Gate)

Mục tiêu: Đảm bảo slide không chỉ đúng gu thẩm mỹ mà còn đạt chuẩn truyền đạt, khả năng đọc và tiếp cận (WCAG / Cognitive Load) theo đúng ngữ cảnh sử dụng thực tế.

---

## 1. Chọn ngữ cảnh trước khi thực thi

Trước Stage 1/2, xác định ngữ cảnh từ yêu cầu. **Mặc định `conference_pitch`** khi người dùng không nêu chế độ. Nếu người dùng yêu cầu slide để đọc/gửi tài liệu thì chọn `reading_deck`; nếu yêu cầu bám sát nguyên bản bất kể khả năng đọc thì chọn `strict_reference`. Chỉ hỏi khi hai yêu cầu này xung đột rõ ràng.

> Các chế độ có thể chọn:
> 1. **Slide đọc / Gửi tài liệu (`reading_deck`):** Ưu tiên độ đầy đủ thông tin, đọc rõ trên màn hình máy tính/PDF (Body >= 12pt, Title >= 24pt, tối đa 80–120 từ/slide, khoảng trắng >= 30%, tương phản >= 4.5:1).
> 2. **Slide hội nghị / Thuyết trình trực tiếp (`conference_pitch`):** Ưu tiên quét nhanh trong 3 giây từ hàng ghế sau (Body >= 18pt, Title >= 32pt, tối đa 36 từ/slide, khoảng trắng >= 35%, tương phản >= 4.5:1).
> 3. **Y chuẩn slide gốc (`strict_reference`):** Ưu tiên bám sát 100% tỷ lệ cỡ chữ, mật độ và phong cách thị giác của slide mẫu (chấp nhận cỡ chữ rất nhỏ, phóng đại cực đoan, hoặc mật độ chữ đặc thù nếu slide mẫu vốn như vậy).

Lưu lựa chọn vào biến `ux_mode` (`reading_deck` | `conference_pitch` | `strict_reference`) trong `workspace/output/style_dna.json` (trường `ux_mode`).

Với `conference_pitch`, ưu tiên **một kết luận chính mỗi slide**, câu ngắn đọc trong khoảng 3 giây, tối đa 36 từ hiển thị tính cả tiêu đề, nhãn KPI và ô bảng. Nếu nội dung nhiều, tách slide; phần giải thích chi tiết chuyển sang ghi chú diễn giả hoặc tài liệu kèm theo.

---

## 2. Ma trận ngưỡng đo lường được (Measurable Thresholds)

Agent bắt buộc áp dụng đúng cột ngưỡng tương ứng với `ux_mode` đã chọn ở Stage 3 (Composition) và Stage 5 (Audit):

| Tiêu chí đo lường | `reading_deck` (Slide đọc) | `conference_pitch` (Hội nghị) | `strict_reference` (Y chuẩn gốc) |
| :--- | :--- | :--- | :--- |
| **Body font tối thiểu** | `>= 12 pt` | `>= 18 pt` (lý tưởng `24 pt`) | Theo `style_dna.json` (không ép sàn) |
| **Title font tối thiểu** | `>= 24 pt` | `>= 32 pt` | Theo `style_dna.json` |
| **Section / KPI số** | Theo Style DNA | `>= 24 pt` / `>= 28 pt` | Theo `style_dna.json` |
| **Footnote / Axis label** | `>= 9.5 pt` | `>= 12 pt` | Theo `style_dna.json` |
| **Mật độ chữ tối đa / slide** | `<= 120 từ` (trừ bảng dữ liệu) | `<= 36 từ` (~6 dòng x 6 từ) | Bám sát mật độ của slide mẫu (`±20%`) |
| **Khoảng trắng tối thiểu** | `>= 30%` diện tích canvas | `>= 35%` diện tích canvas | Theo `target_whitespace_ratio` của mẫu |
| **Tương phản chữ thường (WCAG)** | `>= 4.5 : 1` | `>= 4.5 : 1` | Theo mẫu (chỉ cảnh báo nếu `< 3.0 : 1`) |
| **Tương phản chữ lớn / biểu đồ** | `>= 3.0 : 1` | `>= 3.0 : 1` | Theo mẫu |
| **Phân biệt dữ liệu không chỉ bằng màu** | Bắt buộc có direct label / đậm nhạt | Bắt buộc có direct label / đậm nhạt | Khuyến nghị |
| **Chống nhấn mạnh gây mỏi mắt** | Cấm `ALL CAPS` quá 6 từ; ưu tiên **Bold** thay vì *Italic*/gạch chân | Cấm `ALL CAPS` quá 4 từ; ưu tiên **Bold** | Theo `title_casing` của mẫu |

---

## 3. Quy tắc xử lý xung đột (Conflict Resolution Priority)

- **Khi `ux_mode` là `reading_deck` hoặc `conference_pitch`:**
  - Rule `00` có độ ưu tiên **CAO HƠN** slide mẫu.
  - Nếu slide mẫu có độ tương phản chữ/nền `< 4.5:1` -> Agent tự động điều chỉnh độ sáng/tối của `text_primary` trong `style_dna.json` để đạt `>= 4.5:1` mà vẫn giữ đúng họ màu (hue).
  - Nếu slide mẫu dùng cỡ chữ nhỏ hơn ngưỡng sàn -> Agent tự động nâng lên ngưỡng tối thiểu của mode đã chọn và rút gọn nội dung (hoặc tách thêm slide) để giữ nguyên tỷ lệ khoảng trắng.
- **Khi `ux_mode` là `strict_reference`:**
  - `style_dna.json` từ slide mẫu có độ ưu tiên **CAO HƠN** các ngưỡng sàn của Rule `00`.
  - Agent vẫn giữ nguyên quy tắc chống đè chữ (bounding box collision) và chống tràn lề ngoài vùng `full_bleed`.

---

## 4. Điều kiện kiểm định tự động (Verification Gate)

Ở Stage 5 (`skill-aesthetic-critic`), mọi vi phạm ngưỡng trong bảng mục 2 (đối với `reading_deck` và `conference_pitch`) đều bị xếp vào `critical_violations`:
- `contrast_ratio < 4.5` (với normal text) -> **FAIL**, bắt buộc patch màu chữ hoặc thêm scrim nền.
- `word_count > max_words` -> **FAIL**, bắt buộc rút gọn text hoặc tách slide.
- `font_size_pt < min_body_pt` -> **FAIL**, bắt buộc nâng cỡ chữ và rút gọn copy.
- `whitespace_ratio < min_whitespace` -> **FAIL**, bắt buộc giảm bớt phần tử hoặc nới margin.
- Với `conference_pitch`, chạy `audit_conference_composition.py` để chặn chữ thiếu `text_role`, font quá nhỏ, quá 36 từ, tương phản kém và phần tử vượt lề an toàn. Kiểm tra trực quan preview cuối vì chữ trong ảnh/biểu đồ raster và lỗi sau import không có trong JSON.

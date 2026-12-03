# Rule 06: Deck Structure, Auto-TOC & Master Chrome Lock

Mục tiêu: Đảm bảo cấu trúc toàn bộ deck mạch lạc (có Mục lục khi cần) và Header / Footer / Số trang đồng bộ tuyệt đối 100% giữa mọi slide.

## 1. Quy tắc tự động sinh Table of Contents (Auto-TOC)
- **Điều kiện kích hoạt:** Nếu deck có từ **5 slide nội dung trở lên** HOẶC có từ **2 phần (section) trở lên**, `skill-data-storyteller` (Stage 2) **BẮT BUỘC** chèn thêm 1 slide `slide_role: "toc"` (Mục lục / Agenda) ngay sau slide bìa (`cover`), **kể cả khi slide mẫu không có trang TOC**.
- **Cách trình bày TOC:** Không tự bịa phong cách lạ. Dùng đúng `layout_grammar`, cặp font, màu nhấn (`accent`) cho số thứ tự mục (`01`, `02`, `03`...) và khoảng trắng từ `style_dna.json`.
- **Ngoại lệ:** Bỏ qua TOC nếu người dùng chỉ yêu cầu tạo 1–3 slide lẻ hoặc chủ động ghi "không cần mục lục".

## 2. Quy tắc Master Chrome (Cấm vẽ thủ công từng trang)
- **Cấm tuyệt đối:** Agent **KHÔNG ĐƯỢC** tự thêm các element `header`, `footer`, hoặc `slide_number` vào mảng `elements[]` của từng slide trong `slide_composition.json`.
- **Khai báo 1 lần duy nhất:** Mọi thông tin Header (tên section/deck), Footer (bản quyền/tên dự án/ngày), và định dạng Số trang (`02 / 12` hoặc `2`) phải khai báo tập trung tại object `deck_chrome` ở cấp cao nhất của `slide_composition.json`.
- **Vùng an toàn cho Chrome:**
  - Header zone: `y_pct` từ `2.5%` đến `5.5%`.
  - Footer & Slide number zone: `y_pct` từ `93.5%` đến `97.0%`.
  - Nội dung chính của từng slide không được lấn vào 2 dải này (trừ ảnh `full_bleed`).
- **Quy tắc ẩn/hiện theo loại slide (`slide_role`):**
  - `cover`, `section_divider`, `closing`: mặc định **ẩn** Header, Footer và Số trang (trừ khi `style_dna.json` yêu cầu giữ).
  - `toc`, `content`: mặc định **hiển thị đầy đủ** theo `deck_chrome`.
  - Với `conference_pitch`, `deck_chrome.font_size_pt >= 12`; chữ header/footer/số trang phải đạt tương phản >= 4.5:1 và được tính vào giới hạn 36 từ/slide.

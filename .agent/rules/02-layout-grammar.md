# Rule 02: Layout Grammar & Rhythm

Mục tiêu: Học **ngữ pháp bố cục** (layout grammar) của slide mẫu để tự thiết kế bố cục mới phù hợp nội dung mới nhưng vẫn đồng bộ về nhịp điệu.

## Ràng buộc bắt buộc
1. **Không copy tọa độ máy móc:** Nếu slide mẫu có 3 cột nhưng dữ liệu mới có 1 biểu đồ lớn + 2 chỉ số KPI, hãy tổ chức bố cục mới (ví dụ: split 65/35) tuân thủ đúng ngôn ngữ chia khối, bo góc, đường kẻ và độ thoáng của slide mẫu.
2. **Bảo toàn tỷ lệ khoảng trắng (Whitespace Preservation):**
   - Tỷ lệ khoảng trắng của slide mới phải nằm trong biên độ `±15%` so với `whitespace_ratio` của slide mẫu (và tối thiểu `>= 30%` diện tích slide).
   - Không lấp đầy khoảng trống bằng icon trang trí hoặc hộp màu vô nghĩa.
3. **Hệ lưới & Lề an toàn (Grid & Safe Margins):**
   - Mọi phần tử không thuộc dạng `full_bleed` phải nằm trong vùng an toàn: margin trái/phải `>= 5%` chiều rộng slide, margin trên/dưới `>= 6%` chiều cao slide.
   - Mọi tọa độ trong `slide_composition.json` phải căn thẳng hàng theo trục cột/hàng (snap to grid), tránh lệch vặt 2-5px.
4. **Cơ chế nhóm thông tin (Grouping Grammar):**
   - Nếu slide mẫu tách khối bằng **khoảng trắng + đường kẻ mảnh (hairline dividers)** -> Cấm đóng khung tất cả mọi thứ vào các hộp bo góc đổ bóng (card soup).
   - Nếu slide mẫu dùng **Bento cards nền nhạt không viền** -> Giữ nhất quán bán kính bo góc (`border_radius_px`) và khoảng cách rãnh (`gutter_px`).
5. **Cấm va chạm:** Không có hai phần tử nội dung nào được đè bounding box lên nhau trừ khi có khai báo rõ `z_index` và `overlay_intent` (ví dụ: chữ trắng trên ảnh đã có lớp phủ tối).

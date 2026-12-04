# Rule 04: Data Purpose & Taste-Aligned Visualization

Mục tiêu: Triệt tiêu tình trạng biểu diễn số liệu phức tạp một cách vô định hướng (data dump) và đảm bảo bảng/biểu đồ mang đúng gu thẩm mỹ của slide mẫu.

## Ràng buộc bắt buộc
1. **Quy tắc 1 Slide = 1 Takeaway:**
   - Mọi slide chứa số liệu phải có `action_title` là một câu kết luận cụ thể (ví dụ: *"Doanh thu Q4 tăng 34% nhờ nhóm khách hàng Enterprise"*), **CẤM** dùng tiêu đề mô tả chung chung (ví dụ: *"Báo cáo doanh thu Q4"*).
2. **Bắt buộc khai báo Comparison Intent:**
   - Mọi khối dữ liệu trong `content_plan.json` phải chọn 1 trong 6 mục đích: `trend`, `comparison`, `composition`, `distribution`, `ranking`, `matrix_tradeoff`.
   - Chọn dạng biểu diễn tương ứng:
     - `trend` -> Line chart / Area chart (tối đa 4 đường, chỉ highlight 1 đường chính).
     - `ranking` / `comparison` -> Horizontal bar (khi nhãn dài) hoặc Vertical bar.
     - `composition` -> Stacked bar (100%) hoặc Donut (tối đa 4 lát, gộp phần nhỏ thành "Khác").
     - `matrix_tradeoff` -> Bảng so sánh có cột/hàng được highlight rõ.
3. **Kỷ luật xử lý bảng phức tạp (Anti-Excel Dump):**
   - Một bảng trên slide tối đa **5 cột x 6 hàng** (tính cả header). Nếu dữ liệu thô lớn hơn, bắt buộc gom nhóm (aggregate), lấy Top N + "Khác", hoặc tách thành 2 slide.
   - Bắt buộc làm nổi bật đúng **1 hàng hoặc 1 cột trọng tâm** bằng màu nhấn (`accent`) hoặc độ đậm chữ.
   - Căn phải toàn bộ cột số, căn trái cột văn bản; chuẩn hóa đơn vị (`K`, `M`, `B`, `%`) và tối đa 1 chữ số thập phân.
4. **Thẩm mỹ biểu đồ & Thẻ KPI (Chart & Card Taste):**
   - Biểu đồ vẽ bằng `render_styled_chart.py` phải tắt khung thừa (`top`/`right` spines), ẩn lưới rối, dùng màu trung tính (`text_muted` / xám nhạt) cho dữ liệu nền và chỉ dùng màu `accent` từ `style_dna.json` cho điểm/cột phục vụ Takeaway.
   - Gắn trực tiếp data label cho các điểm trọng tâm thay vì bắt người xem dò mắt theo trục Y.
   - **No Decorative Alternation:** Các thẻ KPI hoặc hàng dữ liệu ngang hàng không được tô màu nền đậm xen kẽ kiểu bàn cờ; chỉ tô `accent` cho tối đa 1 mục trọng tâm nhất hoặc giữ đồng nhất màu nền.

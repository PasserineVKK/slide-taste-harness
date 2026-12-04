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

## 6. Quy tắc Bình đẳng Phần tử Ngang hàng (Anti-Slot-Fitting Rule)

1. **Học "Component", không học "Số lượng ô":**
   - Từ slide mẫu, chỉ trích xuất hình thái của **1 đơn vị phần tử** (ví dụ: card nền trong suốt, viền mảnh `#3B7173`, bo góc `16px`, chữ trái to đậm + mô tả phải nhỏ gọn).
   - **Số lượng card/block phải tuân theo số lượng mục trong `content_plan.json` ($N$)**, tuyệt đối KHÔNG ép theo số lượng block của slide mẫu.
2. **Cấm giáng cấp phần tử ngang hàng (No Peer Demotion):**
   - Nếu một nhóm dữ liệu có $N$ mục cùng cấp bậc (ví dụ: 4 nhóm `Group 1..4`, 3 bước, 5 tiêu chí), **TẤT CẢ $N$ mục bắt buộc phải dùng chung 1 kiểu component và kích thước tương đương nhau**.
   - **Cấm tuyệt đối** việc đưa 2 mục đầu vào card lớn rồi nhồi các mục còn lại vào một đoạn text nhỏ/ghi chú ở góc khác.
3. **Ma trận tự co giãn bố cục theo $N$ (Dynamic Cardinality Mapping):**
   - $N = 2$: 2 card xếp dọc hoặc 2 cột ngang.
   - $N = 3$: 3 cột ngang hoặc 3 hàng dọc gọn.
   - $N = 4$: Lưới **2x2** hoặc **4 hàng ngang mảnh (compact stacked rows)** — giảm chiều cao mỗi card để vừa cả 4 thay vì giữ kích thước khổng lồ của mẫu 2 card.
   - $N \ge 5$: Chuyển sang bảng so sánh (Table) hoặc tách thành 2 slide.
4. **Cấm thăng cấp phần tử ngang hàng (No Peer Promotion / No List Cannibalization):**
   - Nếu dữ liệu đầu vào là một danh sách $N$ mục ngang hàng (ví dụ: 4 gạch đầu dòng cùng cấp) và **không có tiêu đề/tóm tắt đi kèm**, **CẤM TUYỆT ĐỐI** lấy mục số 1 phóng to lên làm `Title` rồi đẩy $N-1$ mục còn lại xuống làm body.
   - Bắt buộc giữ nguyên vẹn cả $N$ mục ở cùng một cấp độ hình thái (cùng cỡ chữ, cùng kiểu card/bullet).

## 7. Định tuyến Bố cục theo Ngữ nghĩa (Semantic Layout Routing)

1. **Cấm ánh xạ theo số thứ tự trang (No Index-to-Index Mapping):**
   - Tuyệt đối KHÔNG lấy bố cục của `ref_slide[i]` áp cho `new_slide[i]`. Thứ tự xuất hiện trong slide mẫu không có giá trị ràng buộc thứ tự trong deck mới.
2. **Dữ liệu quyết định Bố cục (Content-First Routing):**
   - Với mỗi slide trong `content_plan.json`, chỉ chọn `archetype_id` trong `layout_catalog` có `best_for` khớp với `comparison_intent` và loại `blocks[]` chính của slide đó.
   - Tuyệt đối KHÔNG nhồi dữ liệu thuộc danh sách `forbidden_for` vào bố cục đó (ví dụ: cấm nhồi bảng số liệu hoặc chuỗi số chart vào bố cục Hypothesis/Quote).
3. **Quy tắc tự tổng hợp khi mẫu thiếu Archetype (Fallback Synthesis):**
   - Nếu dữ liệu mới cần trình bày dạng **Chart** nhưng bộ slide mẫu chỉ có `Cover (A)`, `Hypothesis (B)`, `Table (C)` -> **CẤM** ép dữ liệu chart vào mẫu `B` hoặc `C`.
   - Agent bắt buộc dùng các thành phần nguyên tử từ `style_dna.json` (màu nền, cặp font, lề an toàn, khoảng trắng, kiểu card/hairline) để **tự dựng bố cục `chart_hero` mới** (ví dụ: Action Title trên cùng + Biểu đồ chiếm 60% trái + 2–3 KPI/Takeaway bên phải).

## 8. Đa dạng Nhịp điệu, Motif & Kỷ luật Tô màu

1. **Giới hạn lặp bố cục (Layout Diversity Cap):**
   - Tuyệt đối **KHÔNG** dùng cùng một `layout_archetype` quá **2 slide liên tiếp**.
   - Ánh xạ trực tiếp `content_structure_type` sang đúng motif của mẫu:
     - `process_steps` / `priority_fallback` $\rightarrow$ ưu tiên `horizontal_dot_timeline` hoặc luồng mũi tên ngang.
     - `checklist` / danh sách lựa chọn $\rightarrow$ ưu tiên `pill_badges` hoặc bố cục chia đôi trái–phải (split layout).
     - `tradeoff` / `do_dont` $\rightarrow$ ưu tiên bố cục 2 cột đối chiếu có ranh giới rõ ràng.
2. **Cấm tô màu bàn cờ vô nghĩa (No Decorative Alternation):**
   - Cấm tô màu nền đậm/nhạt xen kẽ kiểu `[Đậm] - [Trắng] - [Đậm]` giữa các mục ngang hàng khi không có ý nghĩa phân cấp.
   - Chỉ tô màu nhấn (`accent`) cho **tối đa 1 mục trọng tâm nhất**, hoặc giữ nền đồng nhất cho toàn bộ các mục ngang hàng.
3. **Khóa độ ôm khung (Tight Box-to-Text Ratio):**
   - Chiều cao của card/box chỉ được lớn hơn chiều cao thực tế của text bên trong từ **1.4x đến 2.2x** (tính cả padding). Cấm vẽ khung chiếm 45–50% chiều cao slide chỉ để chứa 1 dòng chữ 5 từ nằm lọt thỏm ở giữa.
4. **Phá vỡ đơn điệu căn lề (Anti-Over-Centering):**
   - Không căn giữa toàn bộ 100% các slide trong deck. Kết hợp nhịp căn trái/chia đôi bất đối xứng cho các trang danh sách, checklist hoặc văn bản giải thích.
5. **Bắt buộc dùng Signature Motifs:**
   - Toàn bộ deck mới phải vận dụng ít nhất **2 `signature_motifs`** đã trích xuất từ `style_dna.json["layout_grammar"]["signature_motifs"]`.

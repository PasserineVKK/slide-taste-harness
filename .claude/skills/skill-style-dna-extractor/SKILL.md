---
name: skill-style-dna-extractor
description: Phân tích 1 hoặc nhiều slide mẫu để trích xuất Design DNA (tinh thần, gu thẩm mỹ, vai trò màu, typography voice, layout grammar, cách xử lý ảnh và dữ liệu) thành style_dna.json.
---

# Skill: Style DNA Extractor (Stage 1)

## Mục tiêu
"Đọc vị" gu thiết kế của slide mẫu để tạo ra bộ quy tắc tái sử dụng (`style_dna.json`), không chép tọa độ từng ô mà nắm bắt **tinh thần và ngữ pháp thiết kế**.

## Quy trình thực thi
1. **Trích xuất màu định lượng:**
   Chạy lệnh:
   ```bash
   python tools/scripts/extract_color_dna.py --image workspace/reference_slides/<file> --out workspace/output/color_raw.json
   ```
   Nếu có nhiều slide mẫu, chạy cho từng slide và tổng hợp bảng màu nhất quán nhất.

2. **Phân tích thị giác theo 6 trục Design DNA:**
   - **Spirit & Mood:** Xác định tông thái tổng thể (ví dụ: *Swiss Editorial Minimal*, *Consulting Executive*, *Modern Dark Tech*, *Warm Organic Brand*). Ghi rõ 3 tính từ mô tả gu và 3 điều tối kỵ (`anti_patterns`, ví dụ: "không dùng gradient lòe loẹt", "không dùng đổ bóng đậm").
   - **Color Roles:** Gán vai trò chính xác cho từng mã HEX từ `color_raw.json`: `background`, `surface`, `text_primary`, `text_muted`, `accent`, `accent_secondary`, `divider`. Xác định `accent_usage_rule` (ví dụ: chỉ dùng cho số KPI chính và 1 cột highlight, chiếm < 12% diện tích).
   - **Typography Voice:** Xác định cặp font (heading/body + fallback tương đương), tỷ lệ kích thước (`title_pt`, `section_pt`, `body_pt`, `caption_pt`), độ đậm, `title_casing`, `alignment_bias`, và mật độ chữ ưa thích.
   - **Layout Grammar:** Xác định kiểu lưới ưa thích (`asymmetric_split`, `bento_grid`, `editorial_columns`, `minimal_canvas`), cách phân tách nhóm (`whitespace_only`, `hairline_dividers`, `flat_cards`, `bordered_cards`), bán kính bo góc, và `target_whitespace_ratio`.
   - **Signature Motifs (Bắt buộc):** Liệt kê tối thiểu 2–3 hình thái đồ họa đặc trưng tạo nên nhận diện của slide mẫu vào mảng `layout_grammar.signature_motifs` (ví dụ: `pill_badges`, `horizontal_dot_timeline`, `thin_outer_frame`, `asymmetric_split_list`, `numbered_minimal_rows`), và ghi rõ `motif_usage_rule` (mỗi motif dùng cho loại nội dung nào — ví dụ `horizontal_dot_timeline` cho quy trình có thứ tự bước; `pill_badges` cho danh sách quy tắc/lựa chọn ngắn).
   - **Image Direction:** Xác định cách slide mẫu xử lý ảnh (`full_bleed`, `framed_rounded`, `framed_sharp`, `duotone`, `monochrome`, có overlay hay không).
   - **Data Visualization Taste:** Xác định gu trình bày số liệu (nét mảnh hay đậm, ẩn trục/lưới hay không, kiểu highlight cột/hàng, kiểu typography cho số KPI lớn).

3. **Thư viện Archetype (`layout_catalog` — không theo thứ tự trang):**
   - **Cấm** lưu slide mẫu dưới dạng tuần tự `slide_1`, `slide_2`, `slide_3` để tránh việc Stage 3 lặp lại theo thứ tự máy móc.
   - Bắt buộc tách rời từng mẫu thành một tập hợp không có thứ tự trong trường `layout_catalog[]` của `style_dna.json`, mỗi phần tử gắn nhãn chức năng và ranh giới áp dụng rõ ràng (`archetype_id`, `functional_purpose`, `best_for`, `forbidden_for`):
     ```json
     "layout_catalog": [
       {
         "archetype_id": "ref_cover_minimal",
         "functional_purpose": "cover",
         "best_for": ["deck_title", "section_divider"],
         "forbidden_for": ["chart", "table", "kpi_group"]
       },
       {
         "archetype_id": "ref_statement_callout",
         "functional_purpose": "hypothesis_or_quote",
         "best_for": ["single_claim", "hypothesis", "executive_summary"],
         "forbidden_for": ["raw_chart_data", "multi_row_table"]
       },
       {
         "archetype_id": "ref_structured_table",
         "functional_purpose": "comparison_table",
         "best_for": ["matrix_tradeoff", "structured_comparison"],
         "forbidden_for": ["narrative_only", "single_claim"]
       }
     ]
     ```

4. **Xuất kết quả:**
   Ghi file `workspace/output/style_dna.json` tuân thủ chặt chẽ `schemas/style_dna.schema.json`. Nếu không có chế độ rõ ràng, đặt `ux_mode=conference_pitch`; điều chỉnh Design DNA của mẫu để `title_pt >= 32`, `body_pt >= 18`, `caption_pt >= 12`, `target_whitespace_ratio >= 0.35` và tương phản chữ/nền đủ ngưỡng Rule 00.

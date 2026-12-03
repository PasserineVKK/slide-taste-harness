# Rule 03: Image Direction & Visual Treatment

Mục tiêu: Đảm bảo mọi hình ảnh chèn vào slide mới có chung "ngôn ngữ xử lý ảnh" với slide mẫu.

## Ràng buộc bắt buộc
1. **Cấm kéo giãn ảnh (No Stretching):** Mọi ảnh phải được cắt theo đúng tỷ lệ khung đích (`aspect_ratio`) thông qua `tools/scripts/style_image_asset.py` trước khi chèn.
2. **Đồng bộ hình thái khung ảnh:**
   - Tuân thủ `image_treatment.style` trong `style_dna.json` (`full_bleed`, `framed_sharp`, `framed_rounded`, `editorial_cutout`, hoặc `masked_shape`).
   - Giữ đúng bán kính bo góc (`border_radius_px`), viền (`stroke`) và đổ bóng (`shadow`: none / subtle / elevated).
3. **Đồng bộ tông màu & lớp phủ (Color Grading / Overlay):**
   - Nếu slide mẫu dùng ảnh đen trắng, duotone, desaturated, hoặc phủ lớp màu tối (`scrim`) để đặt chữ đè lên -> Bắt buộc áp dụng chính xác bộ lọc tương ứng qua `style_image_asset.py`.
   - Nếu đặt chữ lên ảnh, độ tương phản chữ/nền phải đạt tối thiểu `4.5:1` (tự động thêm gradient scrim nếu cần).
4. **Ưu tiên vùng trọng tâm (Focal Point Crop):** Khi cắt ảnh, giữ vùng trọng tâm (khuôn mặt, chủ thể chính) không bị cắt cụt.

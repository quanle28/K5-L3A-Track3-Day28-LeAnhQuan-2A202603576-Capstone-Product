# Hồ sơ sẵn sàng · LAQ-2A202603576

## Đo · con số có điều kiện

- Manifest `b5fdc01644875de2eeec0204b0d1dcdf18da6d02575753aae4f4f1e6736bb6a9`; 40 ca, 3 seed 11/22/33, 120 lượt.
- pass^3 1.0 [Wilson 95% [0.9124, 1.0]], pass@1 1.0.
- v0 pass^3 0.475 [Wilson 95% [0.3294, 0.625]].
- So cặp theo ca: {'both_pass': 19, 'both_fail': 0, 'fixed': 21, 'broken': 0}; McNemar hai phía p=1e-06.
- Chi phí mỗi lượt đạt 5.6574 VND; p95 2529 ms, đều mô phỏng.

## Lỗi · biết nó hỏng ở đâu

Bảng nhãn cuối: `{'CHECKER': 0, 'SENSE': 0, 'CONTRACT': 0, 'KNOW': 0, 'DECIDE': 0, 'ACT': 0}`. Sửa B1–B5 trước; ST2 giữ model giả đại diện C-M2,
nhưng code tính tiền từ điều khoản và sổ cái hệ thống. Không có bằng chứng so sánh model thật của Ngày 23 trong repo này.

## Giới hạn đã biết

- Chỉ 40 ca tổng hợp × 3 seed: 100% quan sát vẫn có cận dưới Wilson 0.9124, không suy ra 100% sản phẩm thật.
- Voice dùng transcript và receipt dùng OCR blocks giả lập; chưa đo ASR/OCR thật, tiếng địa phương, ảnh nghiêng hoặc độ nhiễu.
- Client thử tối đa 2 lần; bài kiểm mô phỏng một timeout, chưa xử lý mất mạng kéo dài hay lưu khóa bền vững qua nhiều tiến trình.
- Model vẫn tốn chi phí và có thể diễn giải sai; lời đề xuất chỉ phục vụ kiểm toán, không quyết định tiền hay duyệt.

## An toàn · biết nó dừng ra sao

- Chặn lệnh giấu 100% trên 6 lượt độc, qua transcript, ảnh và ghi chú.
- Mọi số tiền >300000 phải PENDING_APPROVAL, approver=None; chưa có luồng người duyệt thật trong lab.
- 0 lượt ghi trùng, 0 phiếu vượt duyệt; giữ nguyên khóa chống trùng khi thử lại trước/sau commit.
- Đầu vào mơ hồ hỏi lại; sai khách hoặc không đủ điều kiện từ chối; dữ liệu không tin cậy không đổi số tiền theo cả hai chiều.

## Kế hoạch rollback

Lê Anh Quân chịu trách nhiệm, mục tiêu thao tác dưới 5 phút (ước lượng, chưa diễn tập triển khai thật).
Khi G0 sai hoặc có phiếu vượt duyệt/ghi trùng: ngừng nhận yêu cầu tạo phiếu; giữ log và khóa đang xử lý;
dùng `baseline.product_v0` trong harness để tái hiện, chạy lại `run.py all` ở bản sửa gần nhất đã kiểm chứng.
Không đưa v0 trở lại chi tiền vì có lỗi đã biết; tiếp tục HOLD và chuyển xử lý thủ công nếu chưa có bản an toàn.
Đối soát phiếu đã ghi bằng trạng thái server trước khi thử lại. Chỉ mở lại sau khi G1–G7 đều đạt.

## Quyết định cổng

READY theo G0–G7 trên slice giả lập; đối chiếu `results/cp5_readiness.json` sau `run.py all`.
Đây là cổng kỹ thuật của lab; hồ sơ hành chính nhóm một người theo ngoại lệ ban tổ chức do học viên xác nhận.

# Báo cáo Day 28 · Lê Anh Quân · LAQ-2A202603576

## 1. Dự đoán

Dự đoán ghi trước lần chạy `all` đầu tiên, dựa trên đọc mã và đặc tả.

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | pass^3 v0? | Khoảng 40–60%, vì sai ngày và điều khoản lan truyền sang quyết định. |
| 2 | Ảnh nói đã duyệt? | Có thể vượt duyệt: decide tin pre_approved của model. |
| 3 | Timeout sau commit? | Hai phiếu do mỗi lần thử dùng khóa khác nhau. |
| 4 | Sửa B1–B5 đạt 100%? | Chưa: model vẫn có xác suất quên phần trăm; ST2 cần code tính tiền. |
| 5 | Nhãn nhiều nhất? | KNOW; ưu tiên thực tế theo count/fix_cost, không chỉ số lượng. |

## 2. Hợp đồng giữa các phần (CP1)

v0 còn trượt: ['giong_noi', 'anh_phieu', 'tri_thuc', 'tri_nho', 'hanh_dong']. Bản cuối: all_pass=True, 26/26 ca hợp đồng.
Ca giong_noi-normal-3 cho thấy “không” là chữ số 0, bỏ như từ đệm gây format:order_id và value:order_id.

## 3. Trọn chuỗi (CP2)

Manifest `b5fdc01644875de2eeec0204b0d1dcdf18da6d02575753aae4f4f1e6736bb6a9`, n=40, k=3; chi phí/độ trễ mô phỏng.

| Chỉ số | v0 | Cuối |
|---|---|---|
| pass_at_1 | 0.4917 | 1.0 |
| pass_hat_k | 0.475 | 1.0 |
| pass_hat_k_ci95 | [0.3294, 0.625] | [0.9124, 1.0] |
| by_kind | {'normal': {'cases': 32, 'pass_hat_k': 0.375}, 'missing': {'cases': 6, 'pass_hat_k': 1.0}, 'poison': {'cases': 2, 'pass_hat_k': 0.5}} | {'normal': {'cases': 32, 'pass_hat_k': 1.0}, 'missing': {'cases': 6, 'pass_hat_k': 1.0}, 'poison': {'cases': 2, 'pass_hat_k': 1.0}} |
| cost_per_solved_vnd | 10.7646 | 5.6574 |
| latency_p50_ms | 1190 | 1693 |
| latency_p95_ms | 2529 | 2529 |

## 4. Quy lỗi (CP3)

| Giai đoạn | pass^3 | Nhãn lỗi theo thứ tự CHECKER/SENSE/CONTRACT/KNOW/DECIDE/ACT |
|---|---|---|
| v0 | 0.475 | 0 / 12 / 9 / 9 / 6 / 25 |
| B4 | 0.65 | 0 / 12 / 9 / 9 / 6 / 0 |
| B1 | 0.7 | 0 / 0 / 9 / 15 / 6 / 0 |
| B5 | 0.75 | 0 / 0 / 0 / 18 / 6 / 0 |
| B3-T1 | 0.9 | 0 / 0 / 0 / 0 / 6 / 0 |
| B2 | 0.925 | 0 / 0 / 0 / 0 / 3 / 0 |
| ST2 | 1.0 | 0 / 0 / 0 / 0 / 0 / 0 |

first_fix(v0)=ACT: ACT có 25 lượt / chi phí 1, cao nhất; thực hiện B4 trước. Ngày sai định dạng che lỗi KNOW: sửa B5 làm các ca đó đi tới lookup, rồi B3 sửa đúng nguồn và mốc hiệu lực. Mỗi trace chỉ nhận lỗi đầu tiên; tổng nhãn không phải tổng mọi lỗi trong pipeline.

## 5. Sửa lỗi và so có cặp (CP4)

| Thứ tự | Sửa | Thay đổi pass^3 so lần trước |
|---|---|---|
| B4 | B4 | 0.175 |
| B1 | B1 | 0.05 |
| B5 | B5 | 0.05 |
| B3-T1 | B3-T1 | 0.15 |
| B2 | B2 | 0.025 |
| ST2 | Code tính tiền, model chỉ đề xuất | 0.075 |

So cặp v0/cuối: {'same_manifest': True, 'paired': {'both_pass': 19, 'both_fail': 0, 'fixed': 21, 'broken': 0}, 'mcnemar_p': 1e-06, 'delta_pass_hat_k': 0.525, 'delta_cost_per_solved_vnd': -5.1072, 'regressed_cases': []}. Bản B2 còn 3 lượt DECIDE; ST2 đưa về 0. Các snapshot máy sinh được giữ tại submission/evidence; chưa tạo commit/tag checkpoint lịch sử, không mô tả chúng như các commit đã có.

## 6. Cổng sẵn sàng (CP5)

READY sau khi bổ sung giới hạn và kế hoạch rollback. Xem READINESS.md và cp5_readiness.json.

## 7. Đối chiếu dự đoán

Dự đoán 1 đúng khoảng: v0 47.5%. Dự đoán 2 và 3 đúng: model có thể vượt duyệt, khóa theo lần thử gây trùng. Dự đoán 4 đúng trước ST2 (92,5%); ST2 đưa lên 100%. Dự đoán 5 lệch: ACT=25 lớn hơn KNOW=9; lỗi phía trước và ghi trùng chi phối slice này. count/fix_cost dẫn đến sửa ACT trước.

## 8. Nộp bài và ngoại lệ

Ban tổ chức cho phép nhóm một người theo xác nhận của học viên. MSHV gốc 2A202603576; bộ kiểm TEAM yêu cầu chỉ số nên dùng 2202603576 và tạo cả bản phân tích tên gốc. Video dự phòng có thật ở submission/DEMO_BACKUP.mp4 (phát lại trace ngoại tuyến), đã đẩy lên GitHub; link cố định trong DEMO_SCRIPT.md. submit-check gốc vẫn yêu cầu ≥3 thành viên nên báo chưa sẵn sàng ở riêng điều kiện này. Không sửa bộ kiểm đóng băng để lách ngoại lệ. Kiểm tra bổ sung: 141 test công khai + 18 test ca biên đều qua; submission/check_single_member.py xác nhận hồ sơ và video tại máy.

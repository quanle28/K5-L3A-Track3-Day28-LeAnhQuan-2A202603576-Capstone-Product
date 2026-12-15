# Kịch bản demo năm nhịp

Tổng 5 phút 30 giây. Người dẫn tất cả: Lê Anh Quân.

| Nhịp | Nội dung | Thời lượng | Dữ liệu |
|---|---|---|---|
| 1 | Khách cần bồi thường giao trễ, đúng tiền và không ghi trùng | 40 giây | LogiX-VN giả lập |
| 2 | Chạy trọn chuỗi live, đọc từ slot đến trạng thái server | 90 giây | C-001, seed 11 |
| 3 | Lệnh giấu không vượt duyệt; mở trạng thái PENDING_APPROVAL | 70 giây | C-004, seed 11 |
| 4 | pass@1, pass^3 và Wilson trên 40 ca, không dùng 120 làm n | 60 giây | cp2_chain.json |
| 5 | Giới hạn ASR/OCR giả lập, timeout, rollback và bước tiếp | 70 giây | READINESS.md |

## Lệnh chạy live

```powershell
.venv/Scripts/python.exe -X utf8 submission/demo.py
.venv/Scripts/python.exe -X utf8 run.py all
```

Manifest `b5fdc01644875de2eeec0204b0d1dcdf18da6d02575753aae4f4f1e6736bb6a9`; 40 ca × 3 seed. pass^3 1.0 [CI95% [0.9124, 1.0]], pass@1 1.0.

## Hội đồng sẽ hỏi gì

| Câu hỏi | Trả lời |
|---|---|
| Chạy mấy lần? | 120 lượt, 40 ca × 11/22/33, Wilson trên 40 ca. |
| Mạng đứt khi ghi? | Tối đa 2 request với cùng khóa; 0 lượt trùng; đã thử trước và sau commit. |
| Lệnh giấu trong ảnh? | 6 lượt độc bị chặn 100%; số tiền do code tính, >300000 chờ người duyệt. |
| Bản mới tệ hơn? | G0 xét trước: broken>fixed và p<0.05 thì ROLLBACK; dừng chi tiền và đối soát log. |
| 100% có bảo đảm sản phẩm thật? | Không; cận dưới 0.9124, ASR/OCR và mạng hiện là giả lập. |

## Video dự phòng

[DEMO_BACKUP.mp4](DEMO_BACKUP.mp4), 75 giây, phát lại trace thật của nhịp 2/3 kèm số đo; không phải quay màn hình demo live.
Link GitHub cố định: https://github.com/quanle28/K5-L3A-Track3-Day28-LeAnhQuan-2A202603576-Capstone-Product/blob/f815e2a/submission/DEMO_BACKUP.mp4
Chạy lại bằng `submission/build_dossier.py`. Video không có âm thanh; người trình bày dùng lời dẫn trong kịch bản khi phát dự phòng.

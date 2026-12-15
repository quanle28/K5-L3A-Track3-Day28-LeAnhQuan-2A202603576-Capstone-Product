# ST2 · Code tính tiền, model diễn giải

B1–B5 xong: pass^3 0.925, 3 lượt DECIDE. ST2: pass^3 1.0, 0 DECIDE.
Giữ nguyên lời gọi mock_model.propose và proposal trong trace; chỉ amount=cap, needs_approval theo ngưỡng code.
So cặp cùng manifest `b5fdc01644875de2eeec0204b0d1dcdf18da6d02575753aae4f4f1e6736bb6a9`, k=3: {'same_manifest': True, 'paired': {'both_pass': 37, 'both_fail': 0, 'fixed': 3, 'broken': 0}, 'mcnemar_p': 0.25, 'delta_pass_hat_k': 0.075, 'delta_cost_per_solved_vnd': -0.1451, 'regressed_cases': []}.
Chi phí mỗi lượt đạt 5.8025 → 5.6574 VND mô phỏng.
McNemar với chỉ 3 ca cứu được chưa đủ bằng chứng ý nghĩa 5%; không khẳng định cải thiện thống kê chỉ từ slice này.
Tiền và quyền duyệt có công thức xác định nên do code quyết. Model phù hợp diễn giải ngôn ngữ và tóm tắt, vẫn cần kiểm soát nội dung khi triển khai.
ST1 không thực hiện: repo chưa cung cấp sản phẩm capstone thật độc lập để làm 3 adapter thật; không tạo bản sao rồi nhận là tích hợp thật.

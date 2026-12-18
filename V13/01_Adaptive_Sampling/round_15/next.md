# Lượt tiếp theo · Adaptive Sampling

Ưu tiên thử SoftLR_Hard so Hybrid áp cùng cổng. Cần tập mới, khóa trước một đối chiếu và học cổng trên kho đã mở. So với Hybrid gốc chỉ là đối chiếu phụ. Tất cả 112 bộ top hiện thuộc phát triển. Giữ riêng 40 lô ngẫu nhiên trên các bộ đã có. Không chấm lại ô đã lưu.

1. Tách tỷ lệ trộn khỏi cổng. Với đặc trưng công khai X, học chéo m(X)=E[U(Carry)−U(Hybrid)|X] từ ô ghép có sẵn. Tối ưu m p trừ τ KL(Bern(p) || Bern(p₀)) cho p=sigmoid(logit(p₀)+m/τ). Giới hạn p₀ trong [0,05,0,95] khi học. Đánh giá chéo theo họ dữ liệu, tính cả thời gian inference. Nguy cơ chính là nhiễu của m lớn hơn hiệu mục tiêu.
2. Phân tích dừng sớm theo chi phí. Thay hard veto bằng một đợt 4 nhãn khi dự báo U âm nhưng bất đồng cao. Với cùng lịch chứng nhận, thử dừng nếu giá trị tăng thêm dự báo từ lịch sử 4 nhãn nhỏ hơn phí dự kiến cho lượt tiếp. Học từ tiền tố trên dữ liệu phát triển tách nhóm. Không xem nhãn còn lại khi chọn. So cả với Keep và Hybrid cùng quyết định bắt đầu.
3. Siết kiểm tra đóng góp lấy mẫu. Dùng đồng hồ chung, giữ u, cổng và hàm dừng hiệu chỉnh cố định. Thử 5% điểm phương sai có chặn theo kiểm tra lượt 15. Thêm đối chứng chọn tỷ lệ theo phương sai và log. Tách kiểm toán LR, 2 lớp, nhiều lớp, và ca q lớn. Không coi bảng thăm dò là xác nhận.
4. Khối cuối có dấu. Thử nghiệm biến đổi s chỉ trên một lưới hữu hạn đã khóa. Kiểm tra lại giới hạn khối lượng và vốn cho từng s. Đối chiếu bộ giải với MILP trước khi tăng kích thước. Chỉ tiếp tục mở rộng nếu lợi ích không điều kiện đủ lớn so phí nhãn và thời gian solver.

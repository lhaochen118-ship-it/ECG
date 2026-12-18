# Adaptive Sampling · Sau lượt 14

Bắt đầu bằng [kết quả](report_vi.md) và [hàng đợi](queue.json). Cả 80 bộ đã mở. Dùng các bảng ô đã lưu. Các đầu vào UCI từ round_13 và ZIP V12 vẫn là nguồn hiệu chuẩn. Kho dự đoán riêng tra theo alias và mã shard trong queue.json. Giữ giao thức W2 làm đối chứng lịch sử.

1. Ưu tiên tách riêng tác dụng của thay p. Với u cố định và lợi ích sau phí ở lịch còn lại, thay mục tiêu E log bằng chênh U dự báo theo chỉ số được mua. Học chéo theo bộ, bắt đầu bằng sáu bộ hiệu chuẩn. Chỉ mở rộng khi cải thiện cả trung vị lẫn trung bình so SFBet. Kiểm đường thay p nhưng giữ nguyên quy tắc u.
2. Thay đạo hàm từng đoạn của PairSafe bằng xác suất lớp nhân giá trị còn lại dự báo tại bước s cố định. Khi giá trị có dấu âm, hàm có thể mất lõm. Chứng minh điều kiện độ dốc không tăng hoặc dùng quy hoạch tuyến tính nguyên trên khối nhỏ để đo khoảng cách. Không cắt mọi giá trị âm để tuyên bố tối ưu U.
3. Trên lô ngẫu nhiên, đo tác động tới thời điểm dừng do d/w. So giữ thống kê gốc và ước lượng d/w hiệu chỉnh π/p ở thử nghiệm cơ chế riêng, không thay cổng cũ trong bảng chính. Thử giá trị liên tục của độ nghiêng thay ngưỡng 0,015. Luôn báo U tuyệt đối so với 0 và tác động bỏ hai bộ mạnh nhất.
4. Dùng panel mới chưa chấm với tách thời gian hoặc nhóm thật khi có thể. Cố định một đối chiếu chính trước khi mở nhãn. Kiểm SF so Hybrid và đối chứng cùng u. Cần đánh giá chéo độc lập và rà tài liệu liên quan trước khi định vị đóng góp.

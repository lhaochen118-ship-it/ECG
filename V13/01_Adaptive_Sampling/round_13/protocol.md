# Khóa V13.1 · 18/12/2026 · Adaptive Sampling

V12 là dữ liệu phát triển. Giữ nguyên router, mô hình, nhãn, lịch dừng, stake, số bước tối thiểu và phí. Dùng kết quả có sẵn cho các đối chứng cũ. Chỉ dựng lại tiền tố dùng cho chính sách mới, kiểm tra một ô và sự khớp của tổng ghép cặp. Không tối ưu trên panel mới.

## P0 · Phân bổ xác suất rồi ngẫu nhiên hóa

Sau tiền tố V11, đặt cᵢᵧ = πᵢ exp(mᵢᵧ). Dưới p, sau khi hỏi dùng xác suất min(1,cᵢᵧ/pᵢ) và bước nhỏ nhất nếu phải cứu, ngược lại lấy bước V12 tối đa với log(πᵢ/pᵢ). UniformCoin chính là p = π. Khóa biến thể chính Flow. Chỉ lấy từ i có max_y cᵢᵧ < πᵢ, giữ lại max(0.05πᵢ,max_y cᵢᵧ). Chuyển sang j có cⱼᵧ > πⱼ cho ít nhất một lớp. Ưu tiên phân đoạn theo tổng xác suất dự báo của những lớp còn trên trần đoạn, dùng C làm dự báo, hòa theo thứ tự chỉ số. Cắt tại 4πⱼ. Giới hạn KL 0.05 bằng co tuyến tính theo chặn lồi. Giữ nguyên nếu hết đoạn hữu ích. Đo E, residual, chênh bước trên phần chung và tổng. Đối chứng Strict chỉ dùng đích mà mọi lớp vốn có m>0 đều còn đạt s=1 sau chuyển. Static dùng C làm trọng số tin cậy cố định qua max C, không dùng m để chọn p. Không chọn biến thể theo panel mới.

## Đối chiếu

Chính duy nhất trên 20 bộ UCI bổ sung là Flow trừ UniformCoin ở 24 nhãn, giá 0.03, α=0.01 và β=0.00005. Ngưỡng thực tế 0.03/128. Yêu cầu cận dưới CI dương, Bad tăng tối đa 0.0005 và Harm tăng tối đa 0.00002. Chỉ đánh giá kết quả vượt ngưỡng thực tế khi hiệu trung bình đạt ngưỡng. CI theo bộ, bootstrap 50000 seed 437, cân bằng split, model, regime. Báo theo họ, LOO và từng regime. Dấu theo 1e−12. Mọi so sánh khác là thăm dò. Không chọn giá, ngân sách hoặc bỏ bộ sau khi xem kết quả. Giữ nguyên từ đầu U=0. Phân biệt lợi ích ròng âm với thua đối chứng.

Dữ liệu mới lấy từ https://archive.ics.uci.edu/static/public/{id}/data.csv theo danh sách và phép biến đổi trong pools13.py. Bỏ cột định danh, CLASS cùng nguồn với NSP, stab cùng nguồn với stabf và thời gian theo dõi 519. Tối đa 4096 dòng theo seed trước chia. Nhóm theo X trùng, thứ tự lớp factorize sort=True. Top 128, mỗi bộ 3 họ × 2 chế độ × 10 split, 256 đường/lô. Ghép đồng hồ V12 offset 120120 trên lịch sử, 131313 trên panel mới. Tách nhãn tương lai khỏi hàm thiết kế. Các mục 16 và 64, hai bước, panel ngẫu nhiên và điều chỉnh khác thuộc thăm dò. Chỉ mở P1 khi kiểm thử P0 đạt.

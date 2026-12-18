# V13.1 · Lượt 14 · Khóa giao thức

Nhánh V14, chỉ Adaptive Sampling. Giữ α=0,01, β=0,00005, giá 0,03, trần 24, V11 gate, lịch dừng, n=128. Không thay tham số sau khi xem panel ngoài. So với UniformCoin có cùng tiền tố tham chiếu. Giữ từ đầu cho U=0. Một ca ở bảng chính là một bộ dữ liệu, mỗi bộ 3 mô hình × 2 chế độ × 10 lần chia, tính trung bình đều trong bộ. CI 95% percentile theo bộ, 50.000 lần seed 437, thêm bootstrap cụm theo họ, W/T/L ở sai số 1e−12, trung vị, LOO, Bad, Harm, T. Mức tác động 0,03/128. Khoảng dưới dương và chênh Bad ≤0,0005, chênh Harm ≤0,00002 là các điều kiện bằng chứng. Không gộp ngân sách hay tập con thành lần lặp độc lập.

## Dữ liệu và thứ tự

1. V12 cal, sáu bộ duy nhất cho học và chọn cấu hình. Giữ dự báo lịch sử tách chéo theo bộ, đường mới offset 14404, 192 đường. Tất cả 60 bộ cũ dùng cho phát triển, tái sử dụng số liệu. Đường mới trên top bất đồng dùng đúng seed và số lần từ lượt 13. Không chấm lại ô cũ.
2. Hai panel UCI cũ có pool ngẫu nhiên mới, giữ nguyên seed và nhóm huấn luyện. Rút 128 chỉ số bằng seed+4402, đồng nhất giữa các mô hình và chế độ. Không cần nhãn để chọn. So độ nhạy với top 128 đã lưu. 256 đường, offset 14402.
3. 20 tác vụ OpenML chưa dùng trong lượt 13, danh sách cố định ở external.json. Tối đa 2.048 dòng theo quy tắc trong openml_data.py, nhóm theo X trùng, tách trước huấn luyện. Top 128 bất đồng, 512 đường, offset 14403. Tách bốn bộ mã nguồn 1049,1050,1053,1067 thành một cụm, các bộ còn lại từng cụm riêng. Chỉ một tương phản chính được khóa tiếp bằng commit trước khi đọc đầu ra đánh giá. Dữ liệu công khai tại URL trong manifest, không đính kèm hồ sơ gốc.
4. Với mọi pool mới, seed huấn luyện 13000000+100×ID+split. Đồng hồ cộng 777777 và offset. Ứng viên chỉ đọc F, C và nhãn đã mua. Ước lượng MC cho các thuật toán khác p, tích phân đồng xu. Khi đánh giá hai lần cuối, tích phân cả cặp trong khối đã chọn. Khóa mọi biến thể trước chấm. Các cặp có thể khác chỉ số, dùng chính phần còn lại của từng phương pháp.

## Thử nghiệm và kiểm soát

- W0. So bộ giải đường gấp khúc hai bước với LP độc lập n=4..7, seed 4401. Dự báo dùng sáu bộ hiệu chuẩn, so C, C làm mềm và phản hồi tiền tố. Kiểm cận nhiễu tỷ số trên từng lô. Giữ nguyên cổng, không trộn Optimal Switching hay nhiều mô hình.
- W1. Kiểm chuyển xác suất trong khối hai bước, thay đồng thời p và u với phân rã bốn ô, tái đánh giá trên lô ngẫu nhiên. Giữ seed theo cặp. Thử lại nếu kém nhẹ. Không coi kết quả phát triển là xác nhận.
- W2. Chỉ mở kết quả OpenML khi hoàn tất kiểm thử và khóa đối chiếu chính. Kết quả âm, biến thể phụ và tương tác đều ghi riêng. Chi phí huấn luyện không nằm trong U.

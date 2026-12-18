# Adaptive Sampling · Lượt 15 · 18/12/2026

**Kết quả chính chưa đủ để xác nhận ưu thế.** Sau khi kiểm tra hai điểm yếu, chính sách thăm dò SoftLR_Hard thắng Hybrid trên 79/112 bộ và thua trên 33 bộ. Có 90 bộ đạt U dương so với giữ nguyên miễn phí. Các số này dùng cho phát triển. Mục tiêu 90% khả năng được nhận tại NeurIPS được giữ nguyên, chưa có cơ sở để gán xác suất đạt mục tiêu.

## Hai phép kiểm khóa trước

| Panel mới | Đối chiếu | Thắng | Hòa | Thua | ΔU trung bình | CI 95% theo bộ |
|---|---|---:|---:|---:|---:|---|
| A, 20 bộ | Carry_IPW so SFBet | 13 | 0 | 7 | +0,0000654 | [−0,0000811, +0,0002126] |
| B, 12 bộ | LRGuard_Dual so Hybrid | 6 | 0 | 6 | −0,0000367 | [−0,000345, +0,000233] |

A giữ quy tắc cược, thay xác suất lấy mẫu và hiệu chỉnh thống kê dừng. B thử thêm quyết định có nên bắt đầu mua nhãn và dùng Hybrid cho hồi quy logistic. B được thiết kế sau A. Hai câu hỏi khác nhau nên không gộp số thắng. Mỗi bộ gồm 3 họ mô hình × 2 chế độ × 10 lần chia, 512 đường mỗi ô. Đã dùng 13 phiên Kaggle CPU riêng tư, 1.920 lô mới. Các phép chấm ngắn dùng CPU cục bộ. Các đối chứng lịch sử lấy từ dữ liệu đã lưu.

- A đạt U 0,028745 so 0,028680, trung vị chênh +0,0000746. Có 19 bộ dương so với 0. Bad giảm 0,00000436 và Harm tăng 0,000000088. Bỏ hai bộ tăng nhiều nhất còn +0,00000157. So với Hybrid, Carry_IPW thắng 8, thua 12 với hiệu −0,000610. Phần giảm tập trung ở LR khi hai dự đoán rất khác nhau.
- B đạt U 0,013088 so 0,013124. Có 8 bộ dương so với 0. Tiết kiệm 0,992 nhãn mỗi lô nhưng mất 0,000269 lợi ích gộp. Bad giảm 0,0000368 và Harm giảm 0,000000391. Trong 720 ô có 52 ô được bỏ thêm. Ở hill-valley, hiệu −0,001262 đủ làm đảo dấu trung bình. Giữ nguyên bộ này. So phụ trên B, Carry_IPW thắng SFBet 7/12, thắng Hybrid 8/12.
- Cả hai phép kiểm ở trạng thái RETRY. Chênh lệch đều nằm trong giới hạn Bad và Harm đã chốt. Cả hai CI chứa 0. [Khóa A](protocol.md) · [khóa B](protocolB.md) · [độ nhạy giá và cụm](sensitivity.csv) · [bỏ từng bộ](omissions.csv) · [các ô chính](paired_primary.csv.gz).

## Thử tiếp sau hai phép kiểm

Thay việc chuyển mọi LR về Hybrid bằng một lần chọn chính sách trước khi mua nhãn. Khi hai mô hình gần nhau, ưu tiên Carry_IPW. Khi chúng khác nhau rất nhiều ở LR, tăng xác suất dùng Hybrid. Giữ cổng Dual để bỏ lô mà cả dự báo U và mức bất đồng đều thấp. [Quy tắc](transfer.md) và [mã lựa chọn](dispatch15.py).

| SoftLR_Hard so Hybrid | Thắng | Hòa | Thua | ΔU | CI 95% theo bộ |
|---|---:|---:|---:|---:|---|
| 52 bộ dùng để xây dựng biến thể | 39 | 0 | 13 | +0,000193 | [0,000081, 0,000303] |
| Chuyển ngược về 60 bộ lịch sử | 40 | 0 | 20 | +0,000105 | [0,0000003, 0,000221] |
| Toàn bộ 112 bộ top 128 | 79 | 0 | 33 | +0,000146 | [0,000069, 0,000227] |
| 112 bộ, áp cùng cổng Dual cho Hybrid | 70 | 0 | 42 | +0,000075 | [−0,000002, 0,000167] |

Trên 112 bộ, U tăng từ 0,018930 lên 0,019076, tương đương 0,77%. Số nhãn mua giảm từ 11,788 xuống 11,142. Bỏ hai bộ tăng nhiều nhất vẫn còn +0,000115. Hiệu trung bình tương đương phí 0,623 nhãn, thấp hơn mốc một nhãn. Khi áp cùng cổng, CI theo bộ cắt 0. Riêng 60 bộ chuyển ngược, cận dưới theo cụm là −0,000006. Hai mô hình cổng đã học chéo giữa các panel, có phụ thuộc giữa các hiệu. Các CI thăm dò không điều chỉnh chọn biến thể hoặc huấn luyện lại cổng. Xem [tách đóng góp](transfer.csv), [trung bình](all_top.csv) và [toàn bộ biến thể](mixture.csv).

## Kiểm tra cơ chế

- 40 bộ lô ngẫu nhiên đã có kết quả cũ. Carry_IPW so SFBet đạt 25 thắng, 3 hòa, 12 thua. Thêm dự báo U để bỏ lô cho 35 thắng, 3 hòa, 2 thua, nhưng chỉ 8 bộ dương so với không mua nhãn. Không tính 40 bộ này lần nữa. [Chi tiết](retry.csv).
- Ưu tiên theo độ lệch chuẩn phần dư cho kết quả kém ở cả 20 bộ A. Sau kiểm tra công thức moment, giới hạn điểm trong [−1,1] rồi trộn 5% với điểm Carry. Biến thể này thắng phiên bản gốc 20/20, thắng SFBet 13/20. So Carry_IPW chỉ tăng 0,000007, CI cắt 0. Giữ RETRY. [Kiểm tra](variance.csv).
- Trên 2.746 tiền tố hiệu chuẩn tới bước cuối, tối ưu giá trị có dấu tăng U có điều kiện khoảng 0,0000134 so với tối đa xác suất chuyển ở cùng bước pha cố định khi bỏ sàn PairSafe. Hiệu gần 0 khi giữ sàn. Đây là kiểm tra cơ chế, không phải lợi ích trung bình toàn lô. [Lập luận](technical.md).
- Đối chiếu bộ giải trên 128 bài MILP và đối chiếu 588 đường qua API chỉ nhận từng nhãn. [Kiểm toán](test_results.json) · [giới hạn](limitations.md) · [hướng tiếp theo](next.md).

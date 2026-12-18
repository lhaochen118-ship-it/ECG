# ECG V12 · Hướng 2 · Optimal Switching Policy

Ngày 17/12/2026 · Báo cáo nghiên cứu · Đánh giá ngoại tuyến bằng CPU

## Quyết định nghiên cứu

**Giữ hướng 2, ưu tiên học lúc dừng và tối ưu mức chuyển.** Trên sáu bộ bổ sung, khi giữ cách bắt đầu của V11, thay hai thành phần này cho lợi ích ròng cao nhất trong nhóm chính sách có chứng nhận đã thử ở cấu hình chính. Việc học lại quyết định bắt đầu chưa thuyết phục. Thử nghiệm tiếp theo nên so sánh hai phiên bản dùng chung quyết định bắt đầu của V11, một dùng đủ hai ngưỡng rủi ro, một giảm cả hai ngưỡng còn một nửa.

Đây là lớp ra quyết định sau khi đã có dự đoán của hai mô hình phân loại. Mỗi nhãn được mua giải quyết xong một trường hợp và loại nó khỏi tập có thể hưởng lợi từ mô hình mới. Khi dừng, chính sách có thể giữ mô hình cũ, hoặc dùng một tỷ lệ pha trộn chung cho các dự đoán còn lại. Ví dụ, nếu chọn s = 0,4 với xác suất p = 0,8, ta rút đúng một lần cho cả lô. Nếu được chuyển, mỗi dự đoán là 60% cũ và 40% mới. Không được thay bằng mức pha 32% cho mọi lần chạy vì hàm mất mát là bậc hai.

## Điều đã chạy

- 6 bộ lịch sử để học, 20 bộ từng đánh giá, 6 bộ bổ sung thuộc nhóm kiểm tra chính. Mỗi bộ có 10 phép chia, 3 họ mô hình, 2 chế độ. Tổng cộng 1.920 cặp dự đoán cố định, gồm 360 cặp mới huấn luyện cho hướng này.
- 512 thứ tự lấy mẫu trên mỗi lô đánh giá, tổng cộng 798.720 đường đi mỗi kịch bản. Mọi phương pháp dùng chung đường đi của V11 khi cùng bắt đầu. Nếu V11 bỏ qua, giữ phương án có điểm cao nhất trước quyết định bỏ qua để chính sách mới có thể bắt đầu.
- Chi phí chính bằng 0,03 cho mỗi nhãn, tối đa 64 trong 128 trường hợp. Đánh giá thêm trần 24 và giá 0,003. Mỗi chính sách được học theo kịch bản. Không tích hợp Adaptive Sampling. Các bảng lịch sử chỉ phục vụ đối chiếu V11 và dữ liệu lịch sử để học bộ định tuyến.
- Mỗi lô là 128 trường hợp có dự đoán bất đồng mạnh nhất trong tập đánh giá. Hai mô hình có cùng họ. Chế độ up tăng số nhóm huấn luyện từ khoảng 1/8 lên 1/2. Chế độ peer có số nhóm huấn luyện bằng nhau, rời nhau. Năng lực thực tế vẫn có thể khác nhau.
- Dữ liệu là benchmark phân loại dạng bảng. Không có bằng chứng để áp dụng cho bệnh nhân, quyết định tín dụng hoặc lô tự nhiên có phân bố khác.

## Cấu hình chính trên sáu bộ bổ sung

U là phần giảm half-Brier trên các trường hợp còn lại trừ 0,03 × số nhãn / 128, tính trên mỗi phần tử của lô gốc. Giữ nguyên từ đầu có U = 0. Bad là xác suất thực hiện chuyển có lợi ích không dương, dùng dung sai 10⁻¹². Harm là trung bình phần âm của lợi ích trước chi phí, tính cả trường hợp không chuyển. Các xác suất đã tích phân theo đồng xu cuối cùng.

| Phương án | U | Nhãn/lô | Bad | Harm × 10⁶ |
|---|---:|---:|---:|---:|
| V11 | 0,020593 | 18,89 | 0,0174% | 1,167 |
| Thêm đồng xu khi V11 chưa chuyển ở mốc cuối | 0,020897 | 18,89 | 0,0183% | 1,176 |
| SameStop, hành động mới tại thời điểm V11 dừng | 0,023575 | 18,89 | 0,0230% | 1,806 |
| Mốc 24 cố định với quyết định bắt đầu của V11 | 0,023238 | 17,87 | 0,0272% | 2,443 |
| Chỉ học thời điểm và bắt đầu, dùng hành động V11 | 0,020755 | 20,80 | 0,0315% | 3,363 |
| Chỉ được chuyển toàn phần hoặc giữ | 0,015003 | 14,60 | 0,0315% | 5,608 |
| Chuyển một phần, không ngẫu nhiên | 0,025364 | 19,64 | 0,0309% | 2,418 |
| Joint, học cả ba quyết định | 0,025941 | 18,26 | 0,0444% | 2,607 |
| SameGate, giữ quyết định bắt đầu của V11 | **0,026147** | **17,00** | 0,0242% | 1,930 |
| SameGate với nửa ngưỡng, thăm dò | 0,023322 | 17,00 | 0,0124% | 0,605 |

### Tách đóng góp

1. V11 → SameStop tăng 0,002982, tức 14,49%, mua đúng cùng nhãn. Tác động gồm cả thay đổi cách tính ngưỡng, tỷ lệ pha, ngẫu nhiên hóa và dự báo.
2. SameStop → SameGate tăng 0,002571 [0,001135, 0,004151]. Hai bên dùng cùng đầu vào, quyết định bắt đầu và bộ tối ưu cuối. Đây là phép so sánh trực tiếp về thời điểm. Số nhãn giảm trung bình 1,89 nhưng khoảng bootstrap cho thay đổi số nhãn vẫn chứa 0.
3. SameGate → Joint giảm 0,000205, thua 5 bộ và hòa 1. Cách bắt đầu mới chưa có lợi thế lặp lại. Joint vượt phiên bản quyết định tất định 0,000577, nhỏ hơn nhiều so với lợi ích từ việc cho phép chuyển một phần.

Joint vượt V11 25,97%, chênh lệch tuyệt đối 0,005349 [0,002069, 0,008388]. So với SameStop, Joint tăng 10,04%, chênh 0,002366 [0,000828, 0,004011]. Hai phép so sánh đều thắng 5/6, kiểm định dấu hai phía p = 0,21875. Khoảng là percentile bootstrap theo bộ dữ liệu, 50.000 lượt, không hiệu chỉnh nhiều phép thử. Chỉ có sáu đơn vị mới. Hàng trăm nghìn đường đi không làm tăng số bộ độc lập.

### Các bộ chưa hòa vốn

| Bộ bổ sung | V11 | Joint | SameGate | SameGate nửa ngưỡng |
|---|---:|---:|---:|---:|
| Arrhythmia | 0,013298 | 0,018030 | 0,018249 | 0,014741 |
| Credit default | −0,003723 | −0,002264 | −0,002212 | −0,002776 |
| Heart | −0,001352 | −0,001959 | −0,001377 | −0,001406 |
| Libras | 0,064453 | 0,072455 | 0,072745 | 0,068507 |
| Phishing | 0,032830 | 0,043917 | 0,044006 | 0,039313 |
| Waveform | 0,018050 | 0,025469 | 0,025469 | 0,021552 |

Credit default có cải thiện tương đối so với V11, nhưng cả hai trường hợp âm vẫn nên được nghiên cứu về khả năng bỏ qua từ đầu. Heart có 267 dòng và 44 biến phù hợp với SPECTF, còn tài liệu bản sao trỏ đến nguồn khác. Không khẳng định danh tính. Loại bộ này, Joint hơn V11 trung bình 0,006540 trên 5 bộ. Tất cả tệp có mã băm và mô tả nguồn trong data/.

## Rủi ro và thử nghiệm lại

Chính sách chính đạt tiêu chí sàng lọc trong DESIGN.md. Tỷ lệ Bad và mức Harm của Joint vẫn cao gấp 2,56 và 2,23 lần V11. Sự tăng này nhất quán về tần suất trên cả 20 bộ cũ. Chứng minh chỉ đảm bảo hai trần tuyệt đối, không đảm bảo thắng V11 về rủi ro. Tính theo đơn vị ban đầu, ước lượng tăng Bad là 0,000270 và tăng Harm là 0,00000144. Cả hai nhỏ hơn biên sàng lọc 0,0005 và 0,00002. Hai biên khá rộng so với nền.

Sau khi thấy kết quả, tôi giữ nguyên bộ dự báo và thời điểm, thử lần lượt hệ số 1, 0,75, 0,5, 0,25, 0,125, 0,0625 cho cả hai ngưỡng. Với SameGate ở 0,5, U cao hơn V11 13,25%, số nhãn giảm 10,01%, Bad giảm 28,65%, Harm giảm 48,16%. Khoảng bootstrap cho chênh lệch Bad là [−0,000138, +0,000029] và cho Harm × 10⁶ là [−1,379, +0,185]. **Chưa xác nhận ưu thế rủi ro**. Riêng ExtraTrees, Harm × 10⁶ đi từ 1,392 ở V11 lên 3,188 ở Joint và về 1,052 ở biến thể này.

Trên 20 bộ cũ, Joint đạt 0,042041 so với V11 0,037818, thắng 17/20. SameGate nửa ngưỡng đạt 0,038680 nhưng thắng 8/20, khoảng chênh lệch chứa 0. Bad tăng từ 0,0120% lên 0,0129%, Harm × 10⁶ giảm từ 1,020 còn 0,748. Không chọn biến thể dựa trên duy nhất sáu bộ.

## Các phép thử phản biện

- Peer trên sáu bộ mới tăng từ 0,001288 lên 0,004203 với Joint. Số nhãn tăng từ 8,20 lên 11,48. Với nửa ngưỡng và SameGate, U = 0,003087. Ở cả ba biến thể mới, hai bộ Credit default và Heart vẫn âm trong chế độ peer.
- Up tăng từ 0,039897 lên 0,047680 với Joint. Số nhãn giảm từ 29,59 còn 25,05.
- Trần 24 cho Joint 0,024579 và SameStop 0,024559. Khoảng chênh lệch [−0,000360, +0,000394]. Giá thấp 0,003 với trần 64 cho Joint 0,030180, V11 0,024637 và SameStop 0,027931.
- Thử thêm 60 quy tắc dừng theo ngưỡng trên tập học. Ba biến thể được chọn theo cách dự báo cho U từ 0,015810 đến 0,019008. Nếu không cần giới hạn rủi ro, pha luôn 50% đạt 0,052769 nhưng Bad là 8,33%. Mốc biết trước tương lai trong lớp chứng nhận đạt 0,030216, chỉ dùng để đánh giá khoảng cách.
- Đối chiếu 2.400 dòng V11, 10.000 trạng thái, 10.000 phân phối thử, 4.096 đường đi liệt kê hết trên bài toán nhỏ, 120 lượt gọi từng nhãn và 798.720 đường đi kiểm tra bất đẳng thức. Chi tiết ở logs/ và SPEC.

## Giá trị khoa học

Điểm mạnh có thể bảo vệ là chứng minh thu gọn tối ưu phân phối liên tục thành một tỷ lệ dương và một xác suất, kết hợp tách sai số chọn tỷ lệ khỏi sai số dừng. Tối ưu chính xác chỉ đúng trong lớp chứng nhận đủ đã định nghĩa và với trung bình dự báo cho trước. Quyết định dừng trong thực nghiệm là xấp xỉ. Việc tái sử dụng lịch sử, dự báo bước sau ngay trên dữ liệu học và số bộ mới ít đều cần nêu khi phản biện. Chưa có cơ sở gán xác suất nhận bài.

Đề xuất cho lần xác nhận độc lập tiếp theo là khóa SameGate, SameGate nửa ngưỡng và SameStop trước khi nhìn nhãn lô mới, dùng các lô tự nhiên cùng một mức giá có căn cứ, so với cách dừng học theo ngưỡng, và đánh giá thêm sai số dự báo bằng cách tách chéo theo bộ dữ liệu. Giữ hướng 3 và mọi bản kết hợp ngoài thư mục này.

# ECG V12 · Adaptive Sampling có thực sự giúp ích?

**Quyết định ngày 17/12/2026 — Giữ hướng này để kiểm chứng, chưa thay thế V11.** Việc đổi mẫu ở lượt cuối cho lợi ích rõ nhất khi số nhãn bị giới hạn. Phần lớn lợi ích quan sát được có thể tái tạo bằng một phép ngẫu nhiên hóa trong kiểm định. Phần tăng riêng do thay đổi xác suất lấy mẫu còn nhỏ.

## 1. Đối tượng nghiên cứu

Khi có hai mô hình F và C, ta cần kiểm tra một số mẫu trước khi quyết định có nên cập nhật các dự đoán còn lại. Mỗi nhãn được mua vừa cung cấp bằng chứng vừa làm giảm số mẫu còn hưởng lợi từ cập nhật. V11 ưu tiên một số mẫu từ đầu. V12 kiểm tra khả năng đổi phân phối lấy mẫu theo nhãn đã biết.

Thử nghiệm dùng 26 bộ phân loại, 6 hiệu chuẩn và 20 đánh giá, gồm 6 bộ bổ sung. Ba họ mô hình ExtraTrees, Random Forest, Logistic Regression được thử trong tình huống tăng dữ liệu huấn luyện và hai mô hình học trên số nhóm bằng nhau. Mỗi bộ có 10 lần chia. Mỗi lô gồm 128 mẫu bất đồng cao. Không huấn luyện chính sách dừng mới, không thử nhiều hơn hai mô hình trong một quyết định.

Lợi ích ròng U = G − 0,03 × T/128. G là tổng cải thiện nửa Brier trên các ca chưa hỏi chia 128, T là số nhãn đã mua. Mức phí 0,03 là giả định theo đơn vị nửa Brier. U = 0 nếu bỏ qua lô từ đầu. Số liệu dưới đây không phải accuracy.

## 2. Kết quả chính đã khóa

Đã thử 24 cách lấy mẫu phản hồi theo nhãn và 4 cách đặt trọng số cố định. Sáu bộ hiệu chuẩn được tách khỏi hai panel đánh giá. Trần ban đầu giữ ở 64 nhãn.

| Phương pháp | U trên sáu bộ bổ sung |
|---|---:|
| V11 | 0,012375 |
| Trọng số cố định học từ lịch sử | 0,012404 |
| Thay trọng số theo thời điểm, bỏ phản hồi nhãn | 0,012416 |
| Cập nhật sau từng nhãn | 0,012415 |

Cách cập nhật liên tục tăng 0,32% so với V11. Khoảng bootstrap mô tả cho chênh lệch với V11 là [−0,000018, 0,000085]. Chưa thể khẳng định phần phản hồi nhãn có tác dụng. Một thử nghiệm thay mạnh xác suất ở mọi mốc còn làm U giảm xuống −0,003851. Đã kiểm tra lại nhánh này bằng NumPy. Chi phí hiệu chỉnh xác suất tích lũy lớn là một lời giải thích khả dĩ.

## 3. Thử lại ở lượt cuối

Sau khi xem thí nghiệm chính, tôi đã thử thêm 32 cấu hình theo mốc. Cấu hình kiểm định ở lượt cuối được chọn trên bộ hiệu chuẩn. Tiếp theo, tôi tính trực tiếp trần xác suất cho từng mẫu và từng lớp giả định. Nếu chọn mẫu i theo phân phối cũ mà dù nhãn nào cũng không đủ bằng chứng, thuật toán có thể hạ xác suất rút i. Nếu i vẫn được rút, bằng chứng được nhân với tỷ lệ xác suất cũ chia xác suất mới. Không có nhãn tương lai nào được dùng để quyết định.

Bảng sau dùng 256 thứ tự mới cho mỗi lô và tính trung bình chính xác qua tất cả khả năng của lượt rút cuối. Hai bên dùng cùng trần áp đặt trước, cùng bộ chọn lô và cùng số nhãn cho mỗi tiền tố.

| Trần | V11 trên 6 bộ mới | DeadCap | Chênh U | Số bộ cải thiện trong 20 bộ |
|---:|---:|---:|---:|---:|
| 16 | 0,000931 | 0,004956 | +0,004025 | 20/20 |
| 24 | 0,010394 | 0,011978 | +0,001584 | 20/20 |
| 32 | 0,012480 | 0,013084 | +0,000604 | 20/20 |
| 48 | 0,012704 | 0,012938 | +0,000234 | 20/20 |
| 64 | 0,012401 | 0,012482 | +0,000081 | 20/20 |

Tại trần 24, mức tăng tương đối là 15,24% trên sáu bộ mới và 5,24% trên 14 bộ cũ. Khoảng chênh bootstrap theo bộ lần lượt là [0,000561, 0,002651] và [0,001665, 0,002995]. Các mức trần được kiểm tra sau khi đã xem dữ liệu. Đây là bằng chứng thăm dò trên cùng các nhãn. Không coi năm lần thắng 20/20 là 100 thí nghiệm độc lập.

Ở trần 24, sáu bộ mới dùng trung bình 11,50 nhãn vì có dừng sớm và bỏ qua. Tỷ lệ phát hành bất lợi tăng từ 0,0065% lên 0,0162%. Mức âm trung bình tăng từ 0,624 lên 0,895 phần triệu. V11 ở trần 64 có U cao hơn DeadCap ở trần 24. Không nên tự chọn trần 24 nếu bài toán thực không áp đặt giới hạn đó.

| Bộ bổ sung | U tại trần 24 | Tăng so với V11 |
|---|---:|---:|
| Adult | 0,004161 | 0,002147 |
| Annealing | 0,031743 | 0,002539 |
| Splice | 0,038193 | 0,003704 |
| Haberman | −0,001410 | 0,000020 |
| Vote | −0,000387 | 0,000262 |
| Wine Quality Red | −0,000436 | 0,000829 |

Ba bộ cuối vẫn có U âm. Trên các bộ đó phương án giữ mô hình và không tốn nhãn còn tốt hơn tính theo trung bình.

## 4. Phát hiện khiến kết luận thay đổi

Tôi đã xây dựng một đối chứng dùng đúng phân phối lấy mẫu V11. Sau khi rút, dùng đồng xu có xác suất phụ thuộc vào tỷ lệ giữa xác suất mới và cũ. Định lý 2 cho điều kiện cần và đủ để tái tạo chính xác phân phối của các lượt phát hành theo chỉ số cuối và mức cập nhật. Với DeadCap, điều kiện luôn thỏa. Kết quả số khớp với sai khác tối đa 2,78 × 10⁻¹⁷.

| Đối chứng, trần 24 | U trên 6 bộ mới | Mức âm trung bình × 10⁶ |
|---|---:|---:|
| V11 | 0,010394 | 0,624 |
| Dùng dự đoán lịch sử thay phản hồi nhãn | 0,010542 | 0,946 |
| DeadCap | 0,011978 | 0,895 |
| CoinMatch, giữ phân phối V11 | 0,011978 | 0,895 |
| PreserveRelease, chuyển xác suất sang mẫu còn cơ hội | 0,011983 | 0,893 |
| UniformCoin, ngẫu nhiên hóa sau khi biết nhãn | 0,012421 | 0,998 |

PreserveRelease tạo ra khối lượng phát hành mà đồng xu với phân phối V11 không thể tái tạo theo đúng chỉ số. Phần U tăng thêm chỉ khoảng 0,00000591. UniformCoin vẫn có U cao hơn, đồng thời mức âm lớn hơn. UniformCoin thay đổi phép kiểm định và được dùng để bác bỏ cách giải thích quá mạnh. Nó không phải là kết quả của một quy trình lấy mẫu tốt hơn.

## 5. Mức độ sẵn sàng

- Kiểm 3.888 trường hợp bằng phân số. Bỏ hệ số hiệu chỉnh cho ví dụ vốn kỳ vọng 1,1721 thay vì 1.
- Khớp 3.360 dòng lịch sử V11. Tái tạo 107.160 lượt rút của 3.328 đường bằng triển khai độc lập. Sai số Brier lớn nhất 4,04 × 10⁻¹⁵.
- So 1.664 lưới trần với NumPy. Tái chạy 7.200 dòng ở trần 24, sai số gain dưới 10⁻¹⁶. Không tuyên bố đã lặp lại từ đầu mọi thí nghiệm.
- CPU cục bộ, chưa chạy Kaggle. Chưa có phản biện độc lập hoặc đăng ký trước công khai. Các giới hạn rủi ro chỉ áp dụng cho mô hình toán học với lô cố định.

**Điểm đáng theo đuổi trong paper** là điều kiện khi nào có thể và khi nào không thể thay chính sách lấy mẫu ở lượt cuối bằng một phép ngẫu nhiên hóa. Trước khi tuyên bố lợi thế thuật toán, cần so với UniformCoin trên dữ liệu chưa xem ở cùng ngân sách và mức hại, với quy tắc xác định trước. Hướng 2 và 3 được giữ riêng cho các lượt sau.

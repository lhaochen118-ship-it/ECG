# ECG V13 · Hướng 3 — Tổng quát hóa cho nhiều mô hình

**Kết luận ngày 17/12/2026.** Nên tiếp tục nghiên cứu bài toán chọn trọng số sau khi đã xem một phần nhãn, với ràng buộc rủi ro trên phần còn lại. Bằng chứng mạnh nhất hiện tại là lợi ích của tối ưu liên tục khi giữ nguyên thông tin kiểm định. Khả năng thắng phương án trung bình đều có kiểm định riêng vẫn phụ thuộc dữ liệu.

## 1. V13 thay đổi gì?

Ví dụ một lô có 128 hồ sơ. Hệ thống hiện dùng mô hình F. Ta có thể mua 24 nhãn, xử lý xong 24 hồ sơ đó rồi cân nhắc đổi cách dự báo cho 104 hồ sơ còn lại. Mỗi nhãn đều có chi phí. Hệ thống được phép giữ nguyên F, thay một phần bằng tổ hợp của K ứng viên, hoặc thay hoàn toàn. Cùng một tỷ trọng áp dụng cho tất cả hồ sơ còn lại.

- **Tối ưu liên tục.** Đặt trực tiếp trọng số của từng ứng viên vào một hàm lõm. Phần còn lại dành cho F. V13 tính được chặn trên của giá trị tốt nhất để người dùng biết nghiệm số còn cách tối ưu bao xa.
- **Thêm trung bình đều làm kênh kiểm định.** Dành một nửa trọng số ban đầu của bằng chứng cho dự đoán trung bình. Tập dự đoán khả thi không đổi. Từng ứng viên có hệ số đặt cược riêng để tránh một ứng viên cực đoan chi phối toàn bộ việc lấy nhãn.
- **Tăng tỷ lệ thay thế đến biên.** Sau khi tìm được tỷ trọng tốt, tăng mức thay thế tới gần mức tối đa vẫn qua điều kiện an toàn. Bước này đánh đổi phần dư bảo đảm lấy lợi ích thực nghiệm. Đối chứng trung bình đều cũng được phép tăng như vậy.

Các thí nghiệm chỉ thay cơ chế của hướng 3. Bộ lọc vào lô dùng từ V11, mỗi lô mua 0 hoặc 24 nhãn. Không kết hợp hai nhánh nghiên cứu kia. Bản thảo kèm theo chứng minh các phát biểu toán học.

## 2. Thí nghiệm chính đã chạy trên CPU

32 bộ phát triển đã dùng ở V12, 6 bộ bổ sung được đánh giá sau khi chốt biến thể, 6 bộ lịch sử khác dùng cho bộ lọc. Ba loại mô hình nền là Extra Trees, Random Forest và Logistic Regression. Mỗi bộ có 5 phép chia nhóm mới, 2 chế độ huấn luyện và 32 thứ tự kiểm định. Tổng cộng 30.720 và 5.760 lượt so sánh theo cặp cho mỗi cách chọn lô ở K=3. Những lượt này tái sử dụng hồ sơ. Đơn vị phân tích là bộ dữ liệu.

Đại lượng chính U là tổng mức giảm nửa Brier trên hồ sơ còn lại, trừ tiền nhãn, chia cho 128. Giá giả định là 0,03 đơn vị mất mát mỗi nhãn. Một lô mua 24 nhãn chịu phí 0,005625 trên mỗi hồ sơ ban đầu. Giữ nguyên và không mua nhãn có U bằng 0. Số liệu này không phải accuracy hay lợi nhuận tiền tệ.

| Phương án K=3 | 32 bộ bất đồng cao | 6 bộ bất đồng cao | 32 bộ ngẫu nhiên | 6 bộ ngẫu nhiên |
|---|---:|---:|---:|---:|
| Lưới kiểu V12, đã tối ưu bước | 0,024675 | 0,007050 | 0,001501 | 0,002360 |
| Tối ưu liên tục | 0,025735 | 0,007193 | 0,001629 | 0,002476 |
| Trung bình kiểm định riêng | 0,027456 | 0,008806 | 0,002953 | 0,003547 |
| Trung bình kiểm định riêng đến biên | 0,036023 | 0,013033 | 0,005228 | 0,006070 |
| V13 thêm trung bình và đi đến biên | **0,039021** | **0,013332** | 0,004835 | **0,006374** |

**Thử nghiệm ghép cặp.** Ở lô bất đồng cao, tối ưu liên tục thắng lưới 32/32 và 6/6 bộ. Chênh lệch U tương ứng +0,001061 và +0,000143. Khoảng bootstrap 95% lần lượt là [0,000474, 0,001806] và [0,000031, 0,000332]. Cả hai dùng cùng nhãn và cùng tối ưu một chiều. Đây là lưới dựng lại có đối chứng, không phải so hai con số lịch sử từ hai giao thức khác nhau.

**Vì sao vẫn thua trung bình?** Với 32 bộ, nếu chỉ kiểm định trung bình mà lấy mẫu theo mức rủi ro chung, U giảm từ 0,027456 xuống 0,021044. Tối ưu trọng số giúp phục hồi một phần lên 0,025735. Vì thế cần tách lợi ích của thuật toán tối ưu và ảnh hưởng của thiết kế kiểm định. Dùng cùng đồng hồ ngẫu nhiên chưa chắc mua cùng nhãn khi thay đổi phân phối.

**Kiểm tra bổ sung sau khi đã xem kết quả.** Giữ nguyên cả kênh trung bình, các nhãn đã mua và cách tăng đến biên, chỉ thay tối ưu liên tục bằng lưới. U giảm từ 0,039021 xuống 0,036588 và từ 0,013332 xuống 0,012532. Tối ưu liên tục thắng trên từng bộ trong hai nhóm. Đối chứng này giải thích cơ chế. Không tính thành lần xác nhận độc lập.

## 3. Kiểm tra đối chứng mạnh nhất

So hai phương án cùng được đi đến biên trên lô bất đồng cao. Chênh lệch trung bình trên 32 bộ là +8,32%, nhưng chỉ thắng 12/32. Một số thắng lợi lớn lấn át nhiều khoản giảm nhỏ. Trên sáu bộ bổ sung, mức tăng là +2,29% với chênh lệch tuyệt đối +0,000299 và khoảng bootstrap 95% [−0,000359, +0,001204]. Kiểm định dấu hai phía cho 4/6 lần thắng cho p = 0,6875. Các khoảng chỉ mô tả độ nhạy theo bộ dữ liệu. Không hiệu chỉnh nhiều phép so sánh.

| Bộ bổ sung | Trung bình đến biên | V13 đến biên | Chênh lệch |
|---|---:|---:|---:|
| Chile | −0,000596 | −0,000955 | −0,000359 |
| Default, mô phỏng | 0,001592 | 0,001790 | +0,000198 |
| ItalyPowerDemand | −0,002698 | −0,003435 | −0,000737 |
| Mroz | −0,002600 | −0,002583 | +0,000017 |
| OSULeaf | 0,084052 | 0,086498 | +0,002446 |
| Wells | −0,001551 | −0,001325 | +0,000226 |

V13 thắng đối chứng trên 4/6 bộ nhưng chỉ 2/6 có U dương. Bỏ OSULeaf, U trung bình còn −0,001302 và chênh lệch còn −0,000131. Dữ liệu chuỗi được dùng như vector đặc trưng, gộp hai phần rồi chia lại theo nhóm. Không suy ra khả năng dự báo theo thời gian.

- **Ngang sức.** Hai nhóm huấn luyện rời nhau cùng số nhóm đặc trưng. U của V13 so với trung bình đến biên là 0,013385 so với 0,012170 trên 32 bộ và 0,009183 so với 0,008851 trên 6 bộ. Đây chỉ là đại diện cho ngân sách huấn luyện tương đương, không đảm bảo năng lực bằng nhau.
- **Extra Trees làm mô hình nền.** U tăng từ 0,020250 lên 0,022572 trên nhóm phát triển. Số sự kiện bất lợi quá ít để kết luận đã khắc phục tổn thất đuôi của các phiên bản trước.
- **Rủi ro.** Ở thử nghiệm chính, V13 đến biên ghi nhận 2/30.720 và 1/5.760 lượt chuyển có gain không dương theo ngưỡng số học. Thiệt hại trung bình không điều kiện là 7,87×10⁻⁷ và 1,27×10⁻⁷. Trung bình đến biên có 3 và 1 sự kiện với thiệt hại 8,99×10⁻⁷ và 4,45×10⁻¹⁰. Bảo đảm lý thuyết áp dụng từng lô với quy trình cố định. Mức khống chế không bao gồm tiền nhãn.
- **K lớn.** Ở 100 ứng viên, tối ưu liên tục hơn lưới 33,9% trên 32 bộ và 12,9% trên 6 bộ. Tuy nhiên V13 đến biên trên 6 bộ đạt 0,011562, thấp hơn 0,012658 của trung bình đến biên. Có một thắng, một hòa và bốn thua. Kho mô hình gồm các biến thể được huấn luyện riêng, có tương quan. Chỉ so các K trên 2 phép chia × 8 thứ tự tương ứng.

## 4. Độ tin cậy và bước tiếp

Chạy lại độc lập từ các dự đoán đã lưu cho kết quả khớp sáu bảng. Đã kiểm tra 192 trạng thái số, 3.840 phép thử tính lõm và tìm kiếm một chiều. SLSQP báo thành công 122/128 lần so sánh, không có nghiệm thành công nào vượt chặn trên quá dung sai. Đã kiểm tra 108 lượt gọi API chỉ được đọc nhãn mua, 72 đối chiếu Brier trực tiếp, kỳ vọng martingale bằng liệt kê và tính bất biến khi nhân bản kênh. Cột số 6 tính từ 0 của hypothyroid trống hoàn toàn, SimpleImputer đã loại cột này. Khoảng tối ưu lớn nhất mỗi hồ sơ dưới 7,82×10⁻¹⁰ cho bộ giải Full ở các bảng chính, không áp dụng cho phương án đã tăng đến biên.

**Quyết định nghiên cứu.** Giữ bộ giải liên tục. Tiếp tục thử kênh trung bình. Giữ riêng các trường hợp chọn ngẫu nhiên và K lớn. Ưu tiên tiếp theo là kiểm tra trên tập chưa dùng xem có thể phân bổ bằng chứng theo mức đa dạng dự đoán trước khi mua nhãn. Đối chứng bắt buộc gồm trung bình kiểm định riêng, cùng quy tắc đi đến biên và quyết định không mua. Không chọn chính sách theo kết quả thật của lô. Cần thêm các đối chứng công bố chạy cùng giao thức và kiểm tra ngoài họ dữ liệu trước khi khẳng định ưu thế tổng quát hay đánh giá khả năng nhận bài.

## 5. Nguồn dữ liệu bổ sung

Các tệp gốc mới không kèm trong ZIP. Dự đoán, nhãn đánh giá và mã kiểm tra mã băm đã kèm. Lệnh refit tải lại theo sources.json, thử nhánh main và master. Tôn trọng điều kiện sử dụng của từng nguồn trước khi phát hành lại.

- [Chile.csv](https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/carData/Chile.csv)
- [Wells.csv](https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/carData/Wells.csv)
- [Default.csv](https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/ISLR/Default.csv)
- [ItalyPowerDemand_TRAIN.ts](https://raw.githubusercontent.com/sktime/sktime/main/sktime/datasets/data/ItalyPowerDemand/ItalyPowerDemand_TRAIN.ts)
- [ItalyPowerDemand_TEST.ts](https://raw.githubusercontent.com/sktime/sktime/main/sktime/datasets/data/ItalyPowerDemand/ItalyPowerDemand_TEST.ts)
- [OSULeaf_TRAIN.ts](https://raw.githubusercontent.com/sktime/sktime/main/sktime/datasets/data/OSULeaf/OSULeaf_TRAIN.ts)
- [OSULeaf_TEST.ts](https://raw.githubusercontent.com/sktime/sktime/main/sktime/datasets/data/OSULeaf/OSULeaf_TEST.ts)
- [Mroz.csv](https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/carData/Mroz.csv)

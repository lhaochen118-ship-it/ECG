# Adaptive Sampling · Kết quả V13.1 ngày 18/12/2026

**Kết luận ngắn.** Có thể thắng đồng xu bằng đổi phân phối ở lần cuối. Phần lợi ích tách riêng này nhất quán nhưng nhỏ. Khi đồng thiết kế cách lấy mẫu và cách đặt cược, hiệu trung bình lớn hơn nhưng chưa ổn định trên bộ chưa xem. Trạng thái hướng là **RETRY**. Chưa đủ cơ sở ước lượng xác suất được nhận tại NeurIPS.

| Phép so với UniformCoin ở 24 nhãn | Bộ dữ liệu | Thắng / hòa / thua | ΔU trung bình | CI 95% theo bộ | U dương / âm so với giữ nguyên |
|---|---|---|---:|---|---|
| Flow, phát triển | 20 lịch sử | 20 / 0 / 0 | +0,00000981 | [0,00000623, 0,00001434] | 18 / 2 |
| Flow, chính P0 | 20 bổ sung | 19 / 0 / 1 | +0,00000796 | [0,00000440, 0,00001193] | 14 / 6 |
| Flow, phụ P2 | 20 kiểm tra khác | 19 / 0 / 1 | +0,00000522 | [0,00000316, 0,00000773] | 16 / 4 |
| Hybrid, chính P2 | cùng 20 kiểm tra | 12 / 0 / 8 | +0,00024142 | [−0,00011966, 0,00062358] | 16 / 4 |

Mỗi bộ có 60 ô. Các tổng theo đường không phải số bộ độc lập. Giữ F từ đầu có U=0. Hai panel mới khác nhau, mỗi panel khóa một đối chiếu. Các phép khác đều thăm dò. Dữ liệu 6 bộ hiệu chuẩn V12 nằm ngoài 60 bộ trên.

## Điều gì tạo ra mức tăng

- **P0** · Ở 20 bộ bổ sung, E=0,00019501, phần dư không thể mô phỏng theo chỉ số là +0,00001126, thay đổi bước trên phần chung là −0,00000330. Tổng tương đương 0,034 nhãn ở giá 0,03. Strict có phần chung bằng 0 về lý thuyết, thắng 15, hòa 5, thua 0. Điểm giảm duy nhất của Flow là UCI 372 với −0,000000117. Thử Strict để phân biệt mất do thay bước với mất do chọn chỉ số. Bảng [by_task.csv](by_task.csv) giữ chi tiết.
- **P1** · Chỉ tối đa log vốn dưới C gây giảm U. Joint giảm 0,002948 trên 20 bộ bổ sung. Kiểm tra lại đường bằng NumPy và mất mát trực tiếp rồi thử 14 biến thể. Prior tăng 0,00003672 trên cùng panel với 16 thắng, 4 thua. Sharp2 tăng 0,00025265 nhưng chỉ 9 thắng, 11 thua. Mức tăng chủ yếu ở ET và RF trong chế độ up. Đây là lý do khóa Hybrid cho panel tiếp theo.
- **P2** · Hybrid dùng Sharp2 ở cây up, Prior ở các ô khác. U tăng từ 0,00618573 lên 0,00642715. Hiệu trung bình bằng chi phí khoảng 1,03 nhãn, không có nghĩa mua ít hơn 1,03 nhãn. Số nhãn trung bình thực tế tăng từ 10,725 lên 10,855. Trung vị ΔU chỉ +0,0000449. CI theo họ cũng cắt 0. Chưa đạt điều kiện xác nhận.
- **Phân rã P2** · Khi giữ mức cược của Hybrid, đổi p có ΔU +0,00051506 so với BetOnly, 18 thắng và 2 thua. Khi cố định mức cược cũ, DrawOnly lại thua UniformCoin 19/20. Hiệu tương tác bốn ô dương 19/20. Tương tác này là kết quả thăm dò. [Đẳng thức cục bộ](analysis_notes.md) giải thích tại sao ghép đúng hai đại lượng có thể quan trọng. Cần kiểm tra độc lập với mục tiêu U.
- **Sau P2** · Đã thử thêm 9 cách ghép và kiểm tra Prior trên phần chưa tính. Relative15 thắng 18/20, 15/20 và 15/20 ở ba panel. Trên panel cuối, ΔU +0,00007895 và CI vẫn cắt 0. Giữ toàn bộ lưới trong [matched_summary.csv](matched_summary.csv). Không thay kết quả chính bằng biến thể chọn sau.

## Rủi ro và kiểm tra

Trên P0 bổ sung, Bad của Flow 0,023880% so với 0,023871%, Harm 1,2703 so với 1,2711 phần triệu. Trên P2, Bad của Hybrid 0,017874% so với 0,015151%, Harm 0,9789 so với 0,8177 phần triệu. P2 tăng cả hai đại lượng, vẫn trong biên đã khóa. Quan sát này không chứng minh tương đương rủi ro. [overall.csv](overall.csv) có kỳ vọng số sự kiện sau tích phân và mức hại khi có sự kiện. [contrasts.csv](contrasts.csv) có các CI, kiểm tra bỏ một bộ và số lần thắng theo ngưỡng 10⁻¹².

Kiểm tra 2.400 lô mới từ 10 phiên Kaggle CPU riêng tư. Tính các chính sách bằng CPU cục bộ theo lô ngắn. Bộ mới không dùng để huấn luyện router. Tái sử dụng bảng cũ, 2.400 ô đối chứng 24 và 64 khớp sai số dưới 6×10⁻¹⁶ khi dựng tiền tố cho nhánh mới. [old_controls.csv](old_controls.csv) tách kết quả V12 dùng ngân sách khác nhau. [limitations.md](limitations.md) ghi phạm vi suy luận.

# Adaptive Sampling · Lượt 14 · Kết quả ngày 18/12/2026

**SelectiveFeedback (SF) cải thiện lợi ích ròng trung bình 3,70% trên 20 bộ OpenML**, theo đối chiếu khóa trước khi chấm. U tăng từ 0,01305235 lên 0,01353527. Chênh lệch +0,00048293 có CI 95% theo bộ [0,00007887, 0,00094995]. Trung vị +0,00018655. SF đạt điều kiện chính của lượt này. Chưa thể kết luận riêng việc thay xác suất rút luôn tốt hơn khi cố định mức cược.

| Tập và chính sách so với UniformCoin | Thắng | Hòa | Thua | ΔU trung bình | CI 95% theo bộ |
|---|---:|---:|---:|---:|---|
| OpenML, 20 bộ mới, SF | 13 | 0 | 7 | +0,000483 | [0,000079, 0,000950] |
| 60 bộ phát triển, SF | 52 | 0 | 8 | +0,000526 | [0,000385, 0,000678] |
| 40 bộ lấy lô ngẫu nhiên, SF | 14 | 3 | 23 | +0,000060 | [−0,000017, 0,000188] |
| Cùng lô ngẫu nhiên, Save15 sau thử lại | 24 | 4 | 12 | +0,000075 | [−0,000002, 0,000202] |
| 60 bộ phát triển, PairSafe | 59 | 0 | 1 | +0,000006 | [0,000004, 0,000008] |

40 bộ thử độ nhạy nằm trong 60 bộ phát triển. Tổng cộng 80 bộ đánh giá riêng biệt, cộng sáu bộ hiệu chuẩn. Mỗi bộ gồm 60 ô, ba họ mô hình, hai chế độ và mười lần chia. Đường MC và các ô không được đếm như bộ độc lập. W2 dùng 512 đường mỗi ô. Các lô bất đồng cao lấy 128 ca có khoảng cách dự báo lớn nhất, các lô ngẫu nhiên lấy đều 128 ca.

## Cách đọc kết quả chính

Trên OpenML, 14/20 bộ có U dương và 6 bộ có U âm so với giữ F miễn phí. Thắng đối chứng theo cặp và có lợi sau phí là hai câu hỏi khác nhau. Mức tăng trung bình có giá trị tương đương phí của 2,06 nhãn. Số nhãn mua thực tế chỉ giảm từ 11,628 xuống 11,618. Hiệu chủ yếu do giảm mất mát trên phần còn lại.

Bad tăng từ 0,01293% lên 0,01431%. Harm tăng từ 0,653 lên 0,746 phần triệu. Cả hai mức tăng nằm trong biên đã khóa. Kết quả này không cho phép tuyên bố rủi ro bằng nhau. Ở giá 0,03, ngưỡng tác động 0,00023438 nằm dưới trung bình nhưng vẫn nằm trong CI. Bỏ từng bộ một vẫn cho hiệu dương, thấp nhất 0,000330. Bỏ hai bộ tăng nhiều nhất (wilt và steel-plates-fault) cho +0,000221, CI cắt 0. Bootstrap gom bốn bộ phần mềm cho CI [0,000080, 0,001029]. Xem [độ nhạy](sensitivity.csv) và [kết quả từng bộ](openml_net.csv).

## Phần đóng góp của từng cơ chế

- SF cập nhật độ tin vào dự báo bằng các nhãn vừa mua ở ET/RF khi mô hình mới có nhiều dữ liệu hơn. Ở các trường hợp khác giữ trọng số cố định. Cả hai đều phối hợp xác suất lấy mẫu với mức cược. Độ co 0,65 được chọn trên sáu bộ hiệu chuẩn. [Quyết định khóa](w2.md) tại commit 052d0aded292 trước khi chấm OpenML.
- So với Frozen, phản hồi chọn lọc thắng 15, thua 5, tăng 0,0000200. So với SFBet giữ cùng quy tắc cược, SF thắng 9, thua 11, tăng 0,0001576 với CI [−0,0000004, 0,0003740]. Khi p thay đổi, nhãn quan sát và cả quỹ đạo sau đó có thể đổi. Tương tác bốn ô dương ở 19/20 bộ. Những đối chiếu phụ này chưa điều chỉnh đa kiểm định.
- Đối chiếu sau W2 với các phương pháp lượt 13 trên cùng 20 bộ mới cho SF thắng Flow 13/20 và thắng Hybrid 11/20. So Hybrid, hiệu +0,000332 có CI [−0,000170, 0,001100]. Chưa đủ bằng chứng vượt Hybrid. [Bảng so sánh](precedent.csv).
- PairSafe bảo vệ khối lượng chuyển ở hai lượt cuối và tạo hiệu nhỏ. PairFree tăng tần suất chuyển nhưng thua về U 59/60. [Lập luận và đối chiếu LP](technical.md) giải thích vì sao hai mục tiêu khác nhau.
- Khi lấy lô ngẫu nhiên, SF làm tăng thời gian mua nhãn ở lô yếu. Save15 ưu tiên giữ lại ca có giá trị dự đoán cao ở các lô Q/n thấp. Kết quả cải thiện về số thắng, CI còn cắt 0. Chỉ 8/40 bộ ngẫu nhiên có U dương cho SF. Không khuyến nghị triển khai đại trà theo kết quả này.

## Kiểm tra và lưu trữ

15 phiên Kaggle CPU thành công trên ba alias cho 3.600 lô mới. Lỗi import khi khởi động đã được sửa và kiểm bằng gói cô lập trước khi gửi lại những kernel lỗi. Các phép chấm ngắn dùng CPU cục bộ. Không tái chạy benchmark đã có. Xác minh tập nhóm và hash dự đoán, so khớp 192 bài LP, kiểm tra biên và so mô phỏng C++ với NumPy. API hỏi nhãn từng ca khớp 485 đường, 8.200 lần hỏi và 26 lô kiểm tra từ mô hình đã khớp. [Kiểm thử](test_results.json) · [bảng tổng hợp](overall.csv) · [từng chế độ](strata.csv) · [từng đối chiếu](contrasts.csv) · [giới hạn](limitations.md) · [việc tiếp theo](next.md).

Mục tiêu 90% khả năng được nhận tại NeurIPS được giữ nguyên. Chưa có phương pháp đáng tin để suy ra con số này từ số bộ thắng. Hướng nghiên cứu còn mở.

# Adaptive Sampling · Lượt 16 · 18/12/2026

**Thay riêng xác suất chọn nhãn thứ 16 giúp tăng lợi ích ròng trên 22/25 bộ UCR mới.** Cả hai chính sách mua đúng 16 nhãn. Mức tăng trung bình +0,00012381, CI 95% [0,00006958, 0,00018166], tương đương phí 0,53 nhãn. Kết quả đạt tiêu chí cho tăng trung bình đã khóa. Chưa đạt mốc thực tế một nhãn. Không suy ra xác suất được nhận tại NeurIPS từ tỷ lệ thắng.

## Cơ chế và bằng chứng

Lượt 15 chưa tách rõ hiệu ứng đổi cách hỏi khỏi hiệu ứng bỏ lô. Lần này cùng 15 nhãn đầu, cùng hàm cập nhật dự báo từ nhãn đã mua, cùng mức cược và cùng quy tắc quyết định sau khi hỏi. Static rút theo cận lỗ. Adaptive phân bổ xác suất theo lợi ích dự báo trên **các ca còn lại** và lượng vốn đủ bảo vệ quyết định. Chọn nhãn có thể làm mất một ca có lợi hoặc đổi bằng chứng, nên cả hai tác động đi vào hàm mục tiêu. Không cần tên họ mô hình để chọn cách hỏi.

| Đối chiếu trên 25 bộ | Thắng | Hòa | Thua | ΔU | CI 95% |
|---|---:|---:|---:|---:|---|
| Adaptive so Static, chính | 22 | 0 | 3 | +0,000124 | [0,000070, 0,000182] |
| Adaptive so giữ nguyên miễn phí | 20 | 0 | 5 | +0,026948 | [0,017839, 0,036336] |
| Có dừng, so cùng quy tắc dừng dùng luật rút tĩnh | 22 | 0 | 3 | +0,000040 | [0,000019, 0,000062] |
| Có dừng, so Static bắt buộc mua | 23 | 0 | 2 | +0,000348 | [0,000225, 0,000457] |
| Chỉ đổi bước pha và đồng xu ở luật rút tĩnh | 25 | 0 | 0 | +0,001285 | [0,000781, 0,001781] |

**Chỉ hàng đầu mang tính xác nhận.** Ở hàng cuối, LegacyStep là bước pha với sàn 0,25 tại cùng tiền tố, khác chính sách Hybrid đầy đủ. Mức cải thiện ở quyết định cuối lớn hơn ở lấy mẫu. Dừng theo giá trị thông tin giảm số nhãn trung bình từ 16 xuống 15,288, nhưng lợi ích theo cách này còn phụ thuộc chất lượng dự báo. Không cộng các hàng.

- Khóa trước tại [75d9f59](https://github.com/lhaochen118-ship-it/ECG/commit/75d9f595ae9cae59ae695e482f2aa6436676eba3), gồm [giao thức](protocol.md), danh sách nguồn, băm dự đoán và mã. 6 phiên Kaggle CPU tạo 900 lô. Ba họ ET, LR, MLP × hai chế độ up, peer × sáu lần chia. Mỗi ô có 256 tiền tố, tổng 230.400. Tích phân theo mọi chỉ số cuối và đồng xu trên nhãn cố định của từng lô. Đơn vị suy luận là bộ dữ liệu.
- U tăng từ 0,02682425 lên 0,02694806, tương đối +0,46%. Trung vị ΔU +0,00007214. CI gom cụm [0,00007068, 0,00018537]. Bỏ hai bộ tăng mạnh nhất vẫn còn +0,00010126. Ba bộ giảm là InlineSkate, Computers, EthanolLevel. Lấy mẫu cùng đồng hồ cho tỷ lệ trùng chỉ số cuối 95,67%. Bad giảm từ 0,03110% xuống 0,03079%. Harm giảm từ 3,59 xuống 3,37 phần triệu.
- Không dùng MLP vẫn thắng 21/25. Riêng MLP thắng 18/25. Với hai mô hình huấn luyện trên cùng số nhóm rời nhau, hiệu +0,000039. Khi mô hình mới có nhiều dữ liệu hơn, hiệu +0,000208. ET peer vẫn có U âm. [Đối chiếu phụ](public_contrasts.csv).
- Thử co 25% về Static để hạn chế tác động khi dự báo sai. Thắng Static 23/25 nhưng hiệu giảm còn +0,000117. Phương án không thấy nhãn dựa vào bốn kịch bản mô phỏng thua Static 22/25. Kiểm tra thêm ba cách nghiêng nhẹ theo q công khai, Adaptive thắng chúng từ 22 đến 23 bộ. Không chọn lại mô hình chính. [Thử lại](ablation.csv).
- Trên 32 bộ đã mở từ lượt 15, Adaptive thắng Static 25/32 ở 12 nhãn, 25/32 ở 16 nhãn và 24/32 ở 24 nhãn. Đây là cùng 32 bộ, không cộng lượt và không so riêng tác động ngân sách do phiên bản solver thay đổi.

## Kết quả toán học và kiểm tra

[Chứng minh](theory.md) đưa ra nghiệm đóng tại lá, tính lõm của bài toán phân bổ, giới hạn regret một bước so oracle biết phân phối trong cùng lớp chứng nhận, điều kiện thắng mọi luật rút tĩnh trong lớp và mở rộng dạng dòng trên cây. Cận sai số tối ưu trung bình theo mô hình dự báo là 0,00000157 trên UCR. Sai số dự báo vẫn chưa bị chặn bằng dữ liệu.

Trên 87 bài toán có lịch sử nhãn giả định, 52 bài cho cận dưới dương của lợi thế thích nghi trước luật tĩnh tối ưu. LP hai bước trên 40 bài tổng hợp có 38 trường hợp cho cận dưới dương. Đây là phép kiểm có kiểm soát. Không tính chúng vào số dataset thắng. Kiểm 512 bài vô hướng, 80 bài với SLSQP, 492 phép kiểm vốn và Brier. API hỏi từng nhãn khớp 560 đường, 8.752 lần hỏi. [Kiểm toán](audit.json) · [theo bộ](by_task.csv) · [đối chiếu](contrasts.csv) · [giới hạn](limitations.md) · [tiếp theo](next.md).

# V14 · Ba hướng phát triển từ Multi-model Generalization

[Điểm bàn giao](../START_HERE.md) · [Quy ước chung](../PROTOCOL.md) · [Xuất phát từ V13.3](../V13/03_Multi_Model_Generalization/README.md)

Cả ba đề xuất dùng chung mốc V13.3. Các số ở đây là số cũ để nhận diện điểm xuất phát. Chưa có kết quả chạy benchmark V14. Bộ kiểm tra nhỏ dùng Python chuẩn tại [check_examples.py](../check_examples.py).

| Mã và tài liệu | Thay đổi duy nhất lúc đầu | Câu hỏi phân định |
|---|---|---|
| [V14.1 · Diversity-Aware Evidence Allocation](01_Diversity_Aware_Evidence_Allocation/README.md) | Thay prior, giữ K, nhãn, stake, luật lấy mẫu | Gỡ thiên lệch do mô hình trùng có làm tăng lợi ích khi các mô hình chỉ gần giống nhau? |
| [V14.2 · Effective Model Complexity](02_Effective_Model_Complexity/README.md) | Dùng J đại diện, giữ luật lấy mẫu | Đổi bao nhiêu sai số dự đoán lấy bao nhiêu kênh kiểm định? |
| [V14.3 · Adaptive Mean Protection](03_Adaptive_Mean_Protection/README.md) | Chọn trước nhãn hoặc dịch từ cùng kiểm định MeanMax | Có khống chế được mức thiệt so với trung bình mạnh ở K lớn? |

## Thứ tự khuyến nghị nếu chỉ chọn một việc mỗi lần

1. Bắt đầu V14.2 P0. Kiểm trường hợp hướng hiếm, chứng minh chặn phủ và kiểm mức mất tối đa trên cùng đường. Đây là hướng có câu hỏi toán học rõ nhất. Không cần chờ fit lại 100 mô hình để kiểm các mệnh đề.
2. Chạy V14.1 độc lập từ V13.3 để xác định lợi ích nào đến từ prior. Chỉ sau khi có bảng riêng mới tạo thư mục kết hợp nếu cần.
3. Chạy V14.3 nếu mục tiêu chính là vượt MeanMax trong thực tế. Tính ngay ngân sách còn lại sau khi tăng tới biên trước khi đầu tư huấn luyện bộ chọn.

## Ba nhận định cần giữ đúng

- K=3, cùng thiết kế và nhãn, Full thắng Grid trên 38/38 bộ. Full vẫn thua kiểm định riêng trung bình trên 25/32 bộ phát triển.
- Với bước đến biên, AnchorMax trừ MeanMax trên sáu bộ từng dùng ở V13 là +0,000299 ở K=3 và −0,001096 ở K=100. Bỏ OSULeaf, chênh K=3 cũng âm.
- Mọi bộ đã được xem trong các báo cáo đều là dữ liệu phát triển khi làm V14. Nếu chưa có panel mới, vẫn thực hiện được kiểm toán, phản ví dụ, ablation và nghiên cứu thăm dò. Gắn nhãn đúng cho kết quả.

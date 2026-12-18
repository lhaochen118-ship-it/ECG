# ECG · Quy tắc chung cho toàn bộ kho mã

Áp dụng cho tất cả hướng nghiên cứu, mọi phiên bản, thư mục và nhánh làm việc. Khi mở nhánh lịch sử, áp dụng quy tắc hiện hành từ main. Quy tắc này thay mọi yêu cầu cũ trái với nó trong hồ sơ bàn giao hoặc mẫu công việc.

- Chỉ khi đã hoàn thành toàn bộ công việc của **một hướng nghiên cứu**, bao gồm thí nghiệm, kiểm tra và phân tích cuối cùng của hướng đó, mới viết **paper và hướng dẫn tái lập**. Viết cả hai **một lần duy nhất vào cuối hướng**. Không soạn, xuất lại hay cập nhật từng vòng. Kết thúc một wave hay một phiên bản chưa đồng nghĩa kết thúc hướng. Giữ nguyên tài liệu lịch sử.
- Trong quá trình làm việc chỉ lưu mã, giả thuyết, lập luận, giao thức khóa trước, cấu hình, seed, hash, log, kiểm thử, số liệu, hạn chế và việc tiếp theo. Tận dụng kết quả đã có. Không chạy lại benchmark đã báo cáo. Tách kiểm tra kỹ thuật nhỏ khỏi benchmark.
- Kết quả giảm nhẹ, chưa rõ hoặc phụ thuộc thiết lập thuộc RETRY. Kiểm tra kỹ mã, thử điều chỉnh có căn cứ, giữ số liệu gốc. Chỉ kết luận FAIL cho biến thể thật sự quá tiêu cực sau kiểm toán và kiểm chứng độc lập. Lỗi triển khai thuộc BLOCKED.
- Xem CLAUDE.md về vận hành và bảo mật. Với các hướng trên V14, đọc START_HERE.md và PROTOCOL.md trước khi triển khai.

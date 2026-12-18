# Lượt 02 · Khóa kiểm tra chuyển miền trước khi chấm

Dùng 25 bộ PMLB theo pmlb.sha256. Tên chọn trước khi xem các kết quả V14.2 của chúng. Kho nguồn https://github.com/EpistasisLab/pmlb/tree/master/datasets, từng tệp datasets/{name}/{name}.tsv.gz được so với SHA-256 trong con trỏ Git LFS. Giữ cả dữ liệu tổng hợp, xem riêng các bộ cùng tiền tố analcatdata. Đây là dữ liệu chưa chấm trong lượt nghiên cứu này, không bảo đảm chưa từng xuất hiện dưới tên khác ở dự án cũ. Không suy diễn độc lập theo người.

Đối chiếu duy nhất để kiểm tra là **FamilyAuditMax trừ AnchorMax**, K=100 top, giá 0,03. Các điều kiện như protocol.md. Điều kiện hỗ trợ tăng gồm CI dưới >0, trung vị dương, cả hai rủi ro đạt, không vi phạm kiểm thử. Mốc thực tế 0,03/128. Chỉ kết luận không thua nếu cận dưới >−0,03/128. Báo riêng MeanMax, Full, Grid, Keep, FamilyMax, CoverMax, random tâm, Base và các biến thể khác là thăm dò. Không thêm cấu hình theo kết quả panel.

- Dùng V13 generate và route, chỉ thay đầu vào, danh sách task và nơi lưu. Thứ tự bộ theo tệp băm, mã seed gốc 20271217 + 1000 × (100 + thứ tự từ 0) + split, thêm 8391 cho đồng hồ. Hai split, ba nền, hai regime và 32 đường. Gộp hàng cùng vector đặc trưng kể cả missing, không để nhóm rò rỉ, không cắt hàng. Nếu một split thiếu 128 hàng đánh giá, thiếu 2 lớp khi fit hoặc quá ít nhóm thì loại cả bộ và nêu lý do. Gate V13 cố định. Không chọn dữ liệu bằng nhãn đánh giá hoặc dấu U.
- Phân tích chênh theo bộ, bootstrap 50.000 seed 437. Đếm đường chuyển hại và báo cả chênh so với giữ nguyên. Cửa đóng giữ U=0. Số đường là lượt mô phỏng phụ thuộc. Không gộp với 38 bộ cũ.

Trước khi mở kết quả, giữ thêm sáu đối chứng thăm dò của retry.md đã thử trên 38 bộ cũ. Không thay biến thể hay đối chiếu chính. Hash các dự đoán và gate được lưu trước khi chấm.

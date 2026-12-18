# Kiểm toán sau PMLB

Đã thấy FamilyAuditMax hơn AnchorMax 22/25 bộ, FamilyMax hơn 17/25. Không thể quy toàn bộ cho nén. Mọi kết quả dưới đây là thăm dò.

- Bổ sung góc thứ tư của bảng 2×2. Giữ đúng w của FamilyAuditMax nhưng cho 100 mô hình và mean được kiểm định. Tính lại stake theo w đó, giữ mean và prior. Đặt tên FullOnFamily. Đối chiếu với FamilyAuditMax bây giờ có cùng nhãn. Phân rã Shapley hai yếu tố tại từng bộ. Kiểm tra chuỗi chỉ số và gate của cả bốn góc. Ô AnchorMax lịch sử chỉ có trung bình, đối chiếu chỉ số qua thiết kế gốc, không dựng lại nhãn bị thiếu.
- Giữ ba ứng viên gốc, tráo 97 mô hình còn lại bằng seed 14201, chia thành nhóm cùng kích thước rồi lấy trung bình. So với cách gộp theo họ trên cùng w của Family và khi tính lại w. So thêm mean riêng đặt cùng w của Family.
- Kiểm định lý bao dưới phép gom lồi, đo mức giảm tổng w và TV phân phối lượt đầu. Thử thay riêng bao center bằng max theo từng kênh. Nếu route không dùng center, trỏ lại kết quả cũ. Không nhân bản số lượt.
- Kiểm nghiệm solver với ca ShrinkAuditMax có gap cao nhất bằng cách tăng số vòng trên đúng một đường. Giữ nguyên phân tích đã khóa.

# Thăm dò P2b

Dùng đúng đường FamilyAuditMax trên PMLB. Chỉ dựng lại tham số chưa lưu để có hành động trước và sau mở rộng, đối chiếu gain sau với CSV thay vì chấm lại đối chứng. Giữ nguyên khối lượng mỗi họ và mean, thử một tia về phía tổ hợp các đỉnh trong từng họ có đạo hàm Brier dự báo tốt nhất. Dự báo lớp là tổ hợp lồi học trên 32 bộ cũ riêng cho regime và mô hình nền, không dùng nhãn PMLB khi học. Giới hạn thay đổi bằng C một phía. Đối chiếu trước và sau mở rộng với H tương ứng, báo tỷ lệ dư bằng 0, độ dài bước, lợi ích và rủi ro. Đây là thử nghiệm cơ chế sau quan sát.

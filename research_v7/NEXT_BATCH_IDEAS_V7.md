# NEXT_BATCH_IDEAS_V7 — hướng cho lần chạy đồng loạt sau (viết sau X0–X3, trước khi đọc X4)

Kế thừa `research_v6/NEXT_BATCH_IDEAS.md` (I-01..I-20). Trạng thái các ý tưởng cũ sau V7:
- I-15 (Γ*) — ĐÃ LÀM (X2/X3): Γ* tách rõ temporal (bike 10, wind 1.25–1.5) với IID (0).
- I-16 (CMM) — ĐÃ LÀM: 0 hại/100 unit dev, E3b lấy 92% oracle; IID chỉ 12/60 triển khai.
- I-17 (so CS) — ĐÃ LÀM: betting ≥ PrPl-EB mọi nơi; t-test có 1 hại → giữ betting.
- I-18 (biến kiểm soát) — ÂM: var ratio ≈ .9–1.0, chia α làm mất power. Không theo tiếp dạng này.
- I-19 (N1, hai chế độ) — viết vào FINAL_REPORT_V7.

## Ý tưởng mới
### J-01 Tăng power IID của CMM: chia V theo "sample splitting" thay vì Bonferroni K ứng viên — ƯU TIÊN 1
IID: retrain_HS là ứng viên tốt nhất ở 54/60 unit và có gain T_eval dương ở 52/60, nhưng CMM chỉ triển khai 12/60. Thử: (i) xếp hạng ứng viên trên nửa đầu V, chỉ
chứng nhận 1 ứng viên trên nửa sau (α toàn phần, không /K); (ii) fixed-sequence testing theo thứ tự đăng ký trước
(retrain_HS → saber_global → ...), mỗi bước α đầy đủ. Cả hai vẫn hợp lệ. Dự đoán: IID deploy tăng 12 → 25+/60.

### J-02 Đường cong Γ*-vs-gain làm sản phẩm báo cáo
Thay vì 1 quyết định, trả về (gain chứng nhận được tại từng Γ). Người dùng chọn Γ theo miền. Dữ liệu đã có (x3 lưu
LCB theo L_w); chỉ cần thêm LCB theo lưới Γ.

### J-03 Ứng viên recent-only có trọng số theo khoảng cách thời gian (giữa recent_only_S và recency_weighted_HS)
Bike: recent_only_S tốt nhất 9/10, recency_weighted_HS hại 18/20. Thử họ τ ∈ {τ_S/4, τ_S/2, τ_S, 2τ_S} trong menu
(K tăng → Bonferroni chặt hơn; kết hợp với J-01).

### J-04 Probe lớn hơn hoặc probe tuần tự cho regime B
100 nhãn quá ít (probe deploy 2/10 bike). Thử probe 300/1000 và probe như e-process dừng sớm khi đủ bằng chứng.
Đo đánh đổi số nhãn ↔ power.

### J-05 Phát hiện concept drift khi có ít nhãn mục tiêu (S1-06 FC 2000/2000 ở drift .8)
N1 nói không thể nếu không có nhãn. Với k nhãn mục tiêu, kiểm tra mean D trên k nhãn ≥ 0 (một phía) trước khi
triển khai; đo power theo k trên S1-06.

### J-06 Xác nhận temporal trên dữ liệu temporal chưa đụng
X4 chỉ có IID (không có dữ liệu temporal mới). Cần 2–3 bộ temporal mới (ví dụ chuỗi năng lượng/giao thông công khai
khác) với sha256 khoá, chạy E3b-style như X3.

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

## Bổ sung sau X5-VARIANTS / X6-FRESH (thang D-033)
Trạng thái J-01..J-04 sau X5: J-01 (sample-splitting) ĐÃ THỬ = split_betting MILD_NEG, split_menu STRONG_POS nhưng kém
menu_clips; J-04 (probe lớn) ĐÃ THỬ = probe 300/1000 MIXED (12/20 E3, 0 hại). Phát hiện chính X5: clip chặt
(.75–.90) / menu nhiều mức clip là bản sửa power IID (46 → 84–89 /120 triển khai vùng A, 0–1 hại).

### J-07 Menu clip mịn + chọn clip có nguyên tắc — ƯU TIÊN 1
Lưới clip {.995,.95,.90,.75} → thêm .5, .6 và "clip theo B/sd mục tiêu" (chọn M trên S sao cho B ≈ k·sd(c−F) trên S).
Bonferroni α/(K·L) tăng chậm (log), lợi ích B giảm tuyến tính. Đo đường gain-captured theo clip (đánh đổi bias của c
bị kéo về F vs power). Xác nhận trên task mới (sau X6).
### J-08 Fixed-sequence với thứ tự dữ liệu-hướng (từ S, không đọc V)
fixseq sai khi thứ tự sai (E3/E3b 10–12/20 vì retrain_HS đứng đầu). Xếp thứ tự theo CV-gain trên S (hoặc theo
H→S thời gian cho temporal). Giữ FWER α nhờ thứ tự xác định trước V.
### J-09 fh_eb / control variate trên menu đã clip
fh_eb và cv chỉ thua betting vì B lớn; khi B nhỏ (clip .75) EB có thể ngang/hơn betting ở n nhỏ. Chạy lại X5 với
fh_eb/cv trên clip .75/.90.
### J-10 Regime B thật: benchmark có concept drift có kiểm soát + probe tuần tự
X5 probe không thể hơn base vì E3 bike/wind không có drift loại B (V và T đồng hướng). Cần benchmark có drift thật
(nhãn đổi theo thời gian, ví dụ đảo dấu một hệ số sau mốc) để đo probe 300/1000 + e-process tuần tự (dừng sớm).
### J-11 Chấm lại FAIL cũ V1–V5 theo thang D-033 và chạy biến thể
Danh sách + biến thể đề xuất: `RECLASSIFICATION_V7.md` (V4 E2 CRB, V5 E2-04 XOR là MILD_NEG → chạy lại với clip chặt
và n lớn).
### J-12 Clip theo vùng (local clip)
Clip c−F theo bin của P-FSCORE thay vì một M toàn cục: vùng mà c lệch xa F (rủi ro) bị kéo mạnh, vùng an toàn giữ
nguyên. Giữ B nhỏ mà không mất gain ở vùng tốt.

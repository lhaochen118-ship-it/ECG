# FINAL_REPORT_V7 — SABER-X (expectile sensitivity certificate) + Certified Model Menu

## 1. Câu hỏi
V6 SABER an toàn nhưng gần như không bao giờ chứng nhận trên dữ liệu thật (W3: 0 chứng nhận ở L_w = .25). Chẩn đoán D1
(V6): phạt Grüss lớn gấp 10–140× độ rộng CS. V7 hỏi: (i) thay Grüss bằng phạt tối ưu (expectile) có giữ an toàn và
lấy lại power không; (ii) chọn trong menu ứng viên (retrain/recency/patch) có chứng nhận có tốt hơn chỉ patch không.

## 2. Lý thuyết (kiểm ở X1)
- **Định lý X1.** inf_{w: E w = 1, sup w ≤ Γ inf w} E[wD] = Γ-expectile của D (mức 1/(1+Γ)). Lớp đối thủ là dịch
  chuyển chung (x, y) có tỉ số mật độ bị chặn Γ, nên cả concept shift trong giới hạn Γ. Trội hơn Grüss. Kiểm số học:
  LP = expectile, sai số 1.1e-14 (X1-01); dominance 10 000/10 000 (X1-05).
- **Định lý X2.** e-process betting trên z = ((D−θ)₊ − Γ(θ−D)₊)/(Γ(B+θ)), đơn điệu theo θ → nghịch đảo bằng chia đôi;
  Γ = 1 trùng bit với CS V6 (X1-02, X1-06). Phủ anytime: miss ≤ 14/2000 ở mọi (họ phân phối, Γ) (X1-04).
- **CMM.** Bonferroni α/K trên K ứng viên xây không dùng V; chọn max-LCB. Phủ đồng thời 0/2000 miss (X1-08).
- **N1 (bất khả).** Không có nhãn mục tiêu thì không chứng nhận nào có power > α chống concept shift tuỳ ý. Hai chế
  độ: A (V lấy từ cửa sổ triển khai → hợp lệ theo thiết kế); B (V từ quá khứ → chỉ là phân tích độ nhạy qua Γ*).
- Prior art (X0-04, PARTIAL_PASS): Delbaen 2013 (đối ngẫu expectile), Casgrain–Larsson–Ziegel 2022 (kiểm tuần tự cho
  phiếm hàm elicitable), Choe–Ramdas 2021 (CS cho hiệu điểm số dự báo). Mới chỉ ở chỗ ghép + đánh giá.

## 3. Kết quả
### X2 tổng hợp (46 design V6, 82 000 rep; GATE_X2 PASS)
- Null trong định lý: 0/32 000 FC. Mọi design trong định lý FC = 0.
- Tilt khai báo: power SABER-X 1.000 / .989 / .016 ở L_w .25 / .5 / 1 (V6: 0 / 0 / 0).
- L_w = 0: trùng V6 hoàn toàn (power giữ nguyên mọi design).
- Ngoài định lý: concept drift .8 → cả hai FC 2000/2000; Γ* = 1.5 ở 96% rep (cờ mong manh, không phát hiện được).
- S1-19 (V6 FAIL 2/2000 ở seed V6): 0/2000 với seed V7 cho cả hai phương pháp.
### X3 dev (100 unit; GATE_X3 PASS)
- SABER-X L_w .25: bike E3b 10/10, wind E3b 10/10, bike E3 10/10, wind E3 10/10, 0 hại (V6: 0 ở mọi unit).
- Γ*: bike 10 (rất bền), wind 1.25–1.5 (mong manh), IID 0.
- CMM-betting: 0 hại/100; E3b lấy 92.5% oracle; IID triển khai 12/60 (retrain_HS là ứng viên tốt nhất 54/60).
- So sánh: PrPl-EB ≤ betting; t-test (không anytime) triển khai 23/60 IID nhưng có 1 hại; cv triển khai ít hơn (var
  ratio ≈ .9–1.0); probe 100 nhãn: 2/10 bike, 0/10 wind.
- Ứng viên ngây thơ: recent_only_S hại 60/60 IID; recency_weighted_HS hại 18/20 bike; retrain_HS hại 13/20 bike.
### X4 xác nhận (4 task OpenML chưa đụng, 40 unit; GATE_X4 PASS)
- Hại 0/40 (CP trên .072). Gain: superconductivity +2.36 (50% oracle), physiochemical +.252 (90%), cpu_activity 0,
  grid_stability 0 (không triển khai). C2 đạt tầm thường ở 2 task.
- Temporal: NOT_RUN (không có dữ liệu temporal mới).

## 4. Kết luận
1. Thay Grüss bằng expectile là cải tiến đúng: giữ nguyên an toàn, power trên envelope khai báo từ 0 → ~1, và lần đầu
   chứng nhận được trên dữ liệu thật (temporal 40/40 unit dev).
2. CMM an toàn (0 hại trên 140 unit dev + xác nhận) và lấy phần lớn gain ở temporal; ở IID còn bảo thủ — điểm yếu chính.
3. Concept drift vẫn không thể chứng nhận khi thiếu nhãn (N1); Γ* là công cụ báo độ nhạy, không phải bảo đảm.
4. Giả thuyết cho V8: mất power ở IID chủ yếu do Bonferroni/K và do CS betting cần n_V lớn khi gain nhỏ so với B.
   Hướng: J-01 (sample splitting / fixed-sequence) — xem `NEXT_BATCH_IDEAS_V7.md`.

## 5. Giới hạn / mối đe doạ hiệu lực
- Dev task trùng V6/V5 (đã thấy trước); chỉ X4 là xác nhận, và chỉ IID.
- C2 của X4 đạt tầm thường ở 2/4 task.
- X4: 1 unit smoke (cpu_activity seed 0) chạy trước khi khoá protocol để kiểm pipeline (đã công bố trong protocol).
- Amendment X3-A1 (số unit kỳ vọng 80 → 100) làm trước khi phân tích dòng full nào.

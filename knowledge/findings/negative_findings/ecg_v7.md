# ECG V7 — negative findings (2026-12-16; chi tiết research_v7/FINAL_REPORT_V7.md)
- V7-N1 (đã sửa ở X5/X6 → V7-P6/P7): Power IID thấp: CMM triển khai 12/60 dev, 14/40 xác nhận; cpu_activity, grid_stability 0/10 (gain ≥ 0 chỉ tầm thường).
- V7-N2: Biến kiểm soát (cv) không giúp: var ratio ≈ .9–1.0, chia α làm giảm triển khai.
- V7-N3: PrPl-EB kém betting ở mọi nơi; t-test (không anytime) có 1 triển khai hại.
- V7-N4 (xem V7-N10): Probe 100 nhãn quá yếu cho regime B (2/10 bike, 0/10 wind).
- V7-N5: Concept drift .8 (ngoài định lý): FC 2000/2000 cho cả V6 và SABER-X — đúng như bất khả N1.
- V7-N6: Novelty chỉ PARTIAL (Delbaen 2013; Casgrain–Larsson–Ziegel 2022; Choe–Ramdas 2021).
- V7-N7: Ứng viên ngây thơ rất hay hại: recent_only_S 60/60 IID, recency_weighted_HS 18/20 bike, retrain_HS 13/20 bike.
- V7-N8 (X5): fh_eb (EB cố định chân trời), control variate (cv_alloc, cv_beta.5) vẫn kém betting sau biến thể (vùng A
  20–29/120 vs 46) — MILD_NEG, không FAIL (hợp lệ, code đúng); cần B nhỏ (J-09).
- V7-N9 (X5): fixed-sequence phụ thuộc thứ tự: retrain_HS đầu → tốt ở IID/X4 nhưng E3/E3b chỉ 10–12/20 (temporal cần
  recent_only_S); split-V mất nửa V (split_betting 30/120). MILD_NEG → J-08.
- V7-N10 (X5): probe 300/1000 nhãn chỉ MIXED (12/20 E3, 0 hại) — benchmark không có dịch chuyển loại B thật nên không
  thể hơn base (20/20); cần benchmark drift thật (J-10).
- V7-N11 (X6): pumadyn32nh 0/10 triển khai với mọi selector (gain oracle 4.7e-6, sd(D) 9.4e-5, n_V 1229 → gain/SE ≈ 1.8):
  giới hạn power của dữ liệu. Clip .75 có thể mất ít gain khi base đã tốt (sarcos captured .95 → .88).

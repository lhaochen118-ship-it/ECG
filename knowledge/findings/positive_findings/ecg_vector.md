# ECG VECTOR (V7.0 package) — positive findings (2026-12-16/17; chi tiết research_v7/vector/STATUS_VECTOR.md)
- VEC-P1: Chứng chỉ hợp lệ ở mọi nơi trong phạm vi định lý: W2 null harmful CP upper ≤ .0076; E2E 0 hại; dữ liệu thật 0 hại / 100 unit; bán tổng hợp null_shift CP .0068. Độ tin cậy cao (5000 rep null / ô).
- VEC-P2: Power vượt SABER trên shift có cấu trúc (n_V 500): M2 .708 vs .089, M3 .999 vs .038, M4 .999 vs 0; bán tổng hợp (X thật) select .782 vs .11, gap 1.0 vs 0. Tiết kiệm nhãn (G3) .80/.50/.875/.95.
- VEC-P3: T3* (Chernoff theo λ) luôn ≤ T3 và ≤ HKZ (k ≤ 64, 4 mức α); hình học coord một phía thắng ball trên M2 (dev probe .65 vs .3).
- VEC-P4: Tối ưu vận hành: screened_lower tương đương bit với betting V6 (A0-26b); optimizer ε-block > 256 dòng dùng hằng số → bộ nhớ 10.5 GB → 325 MB, 34 → 11 s/unit, LCB lệch ≤ 4.6e-12.
- VEC-P5 (W3b, khám phá): batch mode + kẹp hướng ứng viên triển khai 20/20 unit bike, 0 hại (gain ≈ ⅓ ứng viên tốt nhất).
Nguồn: research_v7/vector/{STATUS_VECTOR.md, results/w2/REPORT_full.md, results/w3/REPORT_full.md, reports/theorems.md}.
- VEC-P6 (W5): Bổ đề T5-EB (Bernstein + cận phương sai chỉ từ covariate) hợp lệ (0 trượt / 16 000 lần rút trên 8 task thật) và chặt hơn T5 6–10×.
- VEC-P7 (W5, dev): φ theo bin quantile của F gấp đôi gain batch trên bike (.0065/.0073 vs .0036/.0032), 10/10 triển khai, 0 hại.
- VEC-P8 (W5): warm_start=False làm kết quả độc lập lịch sử giải; W3 chạy lại: 0 quyết định đổi.

# FINAL REPORT V5.1 — theo từng track (mẫu "FINAL REPORT" của AGENT_TEST_EXECUTION_PROMPT_V5.1)

Tài liệu này không claim "90% NeurIPS acceptance" và không claim novelty, vì chưa có so sánh prior art toàn văn
(V4-R0-PRIOR chỉ đánh giá novelty thấp–vừa). Mọi CI là Clopper–Pearson một phía 95%, tính trên k/n unit độc lập.
Số liệu gốc nằm ở `results/<JOB>/summary.json`; diễn giải ở `HANDOFF_V5.md`.

## Track COMMON (W0)

| Mục | Nội dung |
|---|---|
| Test PASS | C0-01, C0-02, C0-03, C0-04 (junit `results/W0-W1/junit_cps.xml`). C0-03 trên mọi unit thật: `results/C0-03-REAL/` (130/130) |
| Test FAIL | không |
| Ghi chú | C0-01 chạy lại sau W2 (khi các lock W3 đã có) vẫn PASS. Loop kq tắt. `ecl/`, `ops/kq.py`, `bench/`, `experiments/`, `tests/` không đổi |

## Track E — Frozen-base certified residual (FrozenBaseCRB)

| Mục | Nội dung |
|---|---|
| Trạng thái định lý | Tính hợp lệ (P[chứng nhận một bước không cải thiện] ≤ α) dựa trên: Z bị chặn chứng minh được (Huber, diff_bound = δM, δ từ y_S), cross-fit toàn learner (V độc lập có điều kiện với đường đi), Bonferroni theo checkpoint. **Được ủng hộ thực nghiệm**: E1 với 35k rep trực tiếp và 2000 rep end-to-end; E2 harmful 0/4500 |
| Test PASS | E0-01..14; E1-01..05, 08, 09; E1-06, 07; E2-01, 02, 03 (gate), E2-06, 07 |
| Test FAIL | **E2-04** (PAIR XOR ở n = 2000: 25% chứng nhận, gain trung vị 0); **E3b-01** (gate dữ liệu thật: 3/8 task dương, không có lợi thế thực dụng). E3-01 dừng ở screening (red flag) |
| REPORTED | E1-10 (power theo drift), E2-05, E2-08, E2-09 |
| Unit raw | E1-DIRECT full 180 task / 35k rep; E1-E2E full 2000 unit; E2 full 4500 unit (cùng số unit ở screening, độc lập); 0 unit lỗi |
| CI chứng nhận sai chính xác | E1 trực tiếp: upper .0029–.0339. E1-06: 1/1000, upper .0047. E1-07: 0/1000, upper ≤ .006. E2-06/07: 0/100 mỗi ô, upper .0295 |
| Power | E1-10: drift .05 thì 15.7% (CI .149–.166), drift .1 thì 66.5%. E2 n = 2000 moderate: 96/96/78/25/88%. n = 500: ≤ 7%. n = 5000: 78–100% |
| Chi phí nhãn | n_update = |S|+|V| ∈ {500, 2000, 5000} (S 60 / V 40). V dùng trung vị khoảng 580 nhãn trước khi dừng (E1-06) |
| Runtime | E1-DIRECT full 69 s; E1-E2E full 240 s (3 worker); E2 screening 3116 s (3 worker), full 2755 s (4 worker); mỗi unit 2–5 s |
| Abstention | Null: 99.9–100%. n = 500: 93–100% kể cả khi có tín hiệu |
| Hạn chế | Power ≈ 0 ở n ≤ 500. PAIR yếu. **Regime temporal: chứng nhận đúng trên V nhưng hại trên T (E3 red flag).** Trên dữ liệu thật chủ yếu abstain. Chỉ chứng nhận Huber; RMSE không chứng nhận. Arm "cross-fit certification" chưa chạy |
| Job được phép tiếp | **E4 bị chặn** (E3b FAIL). Chỉ được làm: một giao thức W4 mới, hẹp hơn (task temporal, V cùng giai đoạn với T), do chủ dự án duyệt |

## Track P — Pareto-safe (IUT global + mọi nhóm)

| Mục | Nội dung |
|---|---|
| Trạng thái định lý | IUT: chấp nhận ⇔ mọi e-process (global iid và từng nhóm có điều kiện) vượt 1/α. Không Bonferroni giữa nhóm. Luồng global tách khỏi luồng nhóm. Allocation dự đoán được (chỉ dùng quá khứ). **Ủng hộ**: P0 và P1 |
| Test PASS | P0-01..05; P1-01..09 (gate) |
| Test FAIL | không. P0-05 lần đầu FAIL do tie-break, đã sửa trước khi khoá P1 |
| REPORTED | P1-10 (overlap null 43/2000); P2-01 |
| Unit raw | P1 full 45 thiết kế × 2000 rep (900 task); P2 full 50 unit; 0 lỗi |
| CI false-safe chính xác | P1: tối đa 51/2000 (P1-06 K10), upper .032; các null khác ≤ .011. P2: 0 accept nên không định nghĩa được tỷ lệ |
| Power | P1-01 ≥ .9975; P1-07 alt 1.0; P1-08 alt .86–.87; P1-09 .999. P2 thật: 0/50 accept |
| Chi phí nhãn | So với uniform, adaptive tiết kiệm 41–72%; so với active RR: 0–6% khi H1 đúng, 15–29% khi có nhóm bị hại. P2: global trung vị 109–4045 nhãn, nhóm 88–1094 |
| Runtime | P1 full 1600 s (1 worker); P2 full 178 s |
| Abstention | P2: 100% ABSTAIN_INSUFFICIENT_EVIDENCE (nhóm < m0 hoặc gain ≪ δM) |
| Hạn chế | Lợi ích allocation chủ yếu là dừng sớm, không phải power. Trên dữ liệu thật không có power ở cỡ V hiện tại. Cỡ nhóm tối thiểu chưa tách thành cột riêng trong summary P1 |
| Job được phép tiếp | P3 **không** khuyến nghị: P2 không có accept nào nên chưa có gì để xác nhận. Nên sửa power trước (gộp nhóm hiếm theo luật đăng ký trước, cận chặt hơn) |

## Track S — Shift-robust certificate (ratio set hữu hạn bin)

| Mục | Nội dung |
|---|---|
| Trạng thái định lý | Với covariate shift và tỷ lệ hằng trên từng bin, ratio set CP (tail δ/(4J)) phủ w với xác suất ≥ 1 − δ. Envelope dưới từng điểm cho cận dưới hợp lệ, nên tổng lỗi ≤ α + δ = .05. **Ủng hộ**: S0 và S1. Khi vi phạm giả định (S1-08/09) thì không có đảm bảo; thực nghiệm sai 0.1–2.5% |
| Test PASS | S0-01..07; S1-01..07, S1-10 (gate, amendment A1) |
| Test FAIL | không |
| REPORTED | S1-08, S1-09; S2-01 |
| Unit raw | S1 full 210k rep (872 task); S2 full 40 unit; 0 lỗi |
| CI chứng nhận sai chính xác | Robust ở null: ≤ 13/5000, upper ≤ .0041. Unweighted ở null có shift: 96–100% sai. S2: 0 chứng nhận robust |
| Coverage | ≥ .9979 (CP lower) ở thiết kế thường; S1-10 bin hiếm .977–.988 (60% abstain đúng luật); S2 20/20 |
| Power | Thiết kế gốc D ±1: gần 0 khi J ≥ 4 (r2 J4 46/5000); J2 r2 .50. Thiết kế A1 nhiễu thấp: .92–1.0. S2 thật: 0/40 |
| Chi phí nhãn | n_V trung vị khi chứng nhận được: 109–3059 (S1). S2: n_V 493–1303. U_S/U_T không nhãn |
| W_max | S1: 1.07 (không shift) … 12.6 (r10); 1.6e5–3.6e5 ở bin hiếm (dẫn tới abstain). S2: 1.35–5.7 |
| Runtime | S1 full 2334 s; S2 full 62 s |
| Abstention | S1-10 rare: 60%; khác 0% |
| Hạn chế | Envelope từng điểm phạt theo E\|D\| nên power thấp. Chỉ đúng với tỷ lệ hằng trên bin ("không phải lời giải density-ratio tổng quát"). Chưa tính độ rộng cận dưới robust |
| Job được phép tiếp | S3 **không** khuyến nghị (S2 0 chứng nhận). Nên làm trước: envelope theo bin (LP), khoá giao thức mới, chạy lại S1 gốc |

## Thất bại, timeout, OOM, non-finite

Mọi job V5 có 0 unit lỗi, 0 timeout, 0 OOM. Các trường hợp non-finite được kiểm bởi E0-13 (fail-closed). Lỗi duy
nhất là P0-05 run 1 (test FAIL rồi sửa), đã ghi ở `results/W0-W1/run1_FAIL_*`.

## Track E — E3 (dữ liệu thật)

- **E3-01 = STOPPED_AT_SCREENING (red flag).** bike_sharing (temporal) ở n = 2000: chứng nhận 5/5 nhưng gain T
  −1.54, vì T (mùa đông) nằm ngoài support của S/V (hè/thu).
- **Unit raw:** screening 120 unit (88 chạy, 32 bỏ qua do n_update > pool, 0 lỗi); full bị dừng sau 28 unit, không
  dùng.
- **Ngoài red flag:** CRB_cert chủ yếu abstain. Khi chứng nhận được thì retrain_HSV thường tốt bằng hoặc hơn, nên
  không có lợi thế thực dụng.
- **E3b-01 (giao thức mới, V cùng giai đoạn với T, commit `c4f9094`):**
  - Screening: 103 unit chạy, 0 lỗi, không red flag.
  - Chứng nhận gây hại: 0/19.
  - Thực dụng: dương chỉ ở bike/wind; dự báo gate FAIL.
  - Lỗi size "full" làm mất 3 task.
  - **Full (sau amendment A1): E3b-01 FAIL.** Median 0; 3/8 task dương; retrain ≥ CRB ở 6/8.
  - **An toàn full:** 0/66 chứng nhận gây hại (CP upper .044).
  - Xem `results/E3b-REAL/FULL_RESULT.md`.
- **E4 không được phép.** Cần giao thức E3 mới (V cùng giai đoạn với T, hoặc bảo vệ support) do chủ dự án duyệt.
- Chi tiết: `results/E3-REAL/RED_FLAG_SCREENING.md`.

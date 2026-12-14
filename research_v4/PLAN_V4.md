# ECG Research Plan V4.0 — Certified residual on LightGBM (+ mở rộng)

Ngày: 2026-12-14. Trạng thái: DRAFT (chưa khóa). Cơ sở: kết quả V3 (`research_v3/STATUS_V3.md`).

## 0. Bối cảnh từ V3

| Bằng chứng V3 | Hệ quả cho V4 |
|---|---|
| D3b PASS: residual G chứng nhận trên ARD memory không gây hại (perm 0/104, nores 0/100), giúp khi có residual (−.089 log vs memory; positive control .75 ở n=2000) | Cơ chế chứng nhận đáng giữ |
| D3/D3b: EGC(M2) vẫn thua LightGBM (+.049 log); D4: ARD memory không chuyển sang task mới | Memory là nút thắt → thay memory bằng base mạnh |
| D3 FAIL vì gate "any step" cần 0/104 (Wilson upper .052 tại 1/104) dù tỷ lệ thật ~1–2% < α | Null phải đủ cỡ mẫu (≥ 400 unit), khóa trước |
| A1, B3 FAIL | Track A/B đóng; không đầu tư thêm |
| Hàng đợi RTX: chờ chiếm 66% tổng thời gian job GPU; CPU Kaggle chạy ngay | CPU-first; GPU chỉ cho TabPFN (track H) |

## 1. Câu hỏi chính

**Q1.** Cho base learner mạnh F = LightGBM fit trên S, một chuỗi hiệu chỉnh residual G được chứng nhận bằng
e-process trên V có (a) **không bao giờ làm hại** ở mức sai lầm ≤ α, và (b) **cải thiện** test loss đủ thường xuyên
để bù chi phí giữ lại V — so với baseline công bằng dùng cùng dữ liệu?

Claim mục tiêu (nếu PASS): *"Certified residual correction là lớp an toàn, model-agnostic: thêm vào bất kỳ base nào
mà xác suất làm tệ đi bị chặn bởi α, và nhặt được cấu trúc base bỏ sót (tương tác, xu hướng tuyến tính, ngoại suy)."*
Không claim: e-process/boosting/early stopping là mới; "beats LightGBM" trừ khi S4 cho thấy.

## 2. Phương pháp: CRB (Certified Residual on Base)

```
S/V split (val_frac .4, như EGC)                    -- trước mọi fit
F  = LGB fit trên S (early stopping trên inner split của S, KHÔNG dùng V)
OOF: K=3 fold trên S → F^(-k) → residual r_S trung thực (không in-sample)
Proposals: họ CONST / LIN / SHAPE / PAIR của EGC (make_block), fit trên r_S
Path: chọn bước tiếp theo bằng OOF risk trên S (y_V không vào)
Certify: ECL._certify_path với reference uV0 = F(X_V); dừng khi e-process không vượt 1/α
Predict: F(x) + Σ certified η·clip(h(x))
```
- Không sửa `ecl/` (quy tắc CLAUDE.md). CRB sống ở `research_v4/lib/crb.py`, import engine chứng nhận của ECL.
- Biến thể base (cùng API `fit(XS,yS)`/`predict(X)`): LGB (chính), KernelMemory B0 (để đối chiếu EGC), Ridge,
  TabPFN (track H, GPU).
- Biến thể dữ liệu: `refit` (sau chứng nhận, fit lại F trên S∪V và phát lại các bước — không còn chứng nhận,
  chỉ báo cáo) và `crossfit-cert` (idea F1).

### Baseline công bằng (bắt buộc trong mọi so sánh)
| Arm | Dữ liệu dùng | Ghi chú |
|---|---|---|
| LGB_full | S∪V, early stopping inner split | baseline thực dụng mạnh nhất |
| LGB_S | S | reference của CRB (F) |
| LGB_SV_es | fit S, early stopping trên V | dùng V "kiểu thường" |
| CRB(LGB) | S + V chỉ cho chứng nhận | method |
| CRB_uncert(LGB) | như trên, nhận mọi bước theo OOF, không chứng nhận | lesion: giá trị của chứng nhận |
| CRB_refit | S∪V sau chứng nhận | báo cáo |
| LGB_tuned (S3+) | Optuna 30 trial trên S∪V, CV | trần thực tế; chỉ báo cáo |

## 3. Track E — CRB trên LightGBM (chính)

### E0-CORRECTNESS (S0, CPU local)
- Test: (1) 0 bước chứng nhận ⇒ predict bit-identical F; (2) đổi y_V không đổi F, proposals, path (chỉ đổi
  certificate); (3) CRB(base=KernelMemory) tái tạo hành vi EGC trên 3 unit D3 (cùng số bước ± 0, RMSE ± 1e-9
  hoặc giải thích khác biệt cấu trúc additive vs joint); (4) seed determinism; (5) không leakage giữa fold OOF.
- Gate: 5/5 pass. Ghi runtime/unit để ước lượng S1.

### E1-NULL-CALIBRATION (S1, Kaggle CPU)
- Null 1 (perm): y hoán vị trước split; 8 task dev × n {500, 2000} × 25 rep = **400 unit**.
- Null 2 (base-đúng): y = teacher LGB (cây sâu, fit trên task thật) + nhiễu Gauss; F cùng họ → không residual
  hệ thống; 200 unit.
- Gate (khóa trước): any-step Wilson upper ≤ .05 trên 400 perm unit (qua khi ≤ 11/400; tỷ lệ thật 1.5% → P(pass) .98, 2% → .89);
  harmful (≥1 bước và test loss > F) Wilson upper ≤ .03 (≤ 5/400); Null 2 harmful upper ≤ .05.
- Nếu FAIL: dừng E, báo cáo (chứng nhận không đúng như lý thuyết trên base cây).

### E2-POSITIVE-CONTROLS (S1, song song E1)
- Cấu trúc cây làm kém, n {500, 2000, 5000} × 10 rep:
  (a) xu hướng tuyến tính mạnh + nhiễu (LIN), (b) tương tác bậc 2 trơn x1·x2 (PAIR), (c) ngoại suy: test có
  x1 ngoài phạm vi train 10% (LIN/SHAPE), (d) hàm trơn sin(3x1) với n nhỏ (SHAPE).
- Gate: CRB/LGB_S ≤ .95 ở ≥ 3/4 cấu trúc tại n=2000; bước chứng nhận đúng họ (≥ 70% bước thuộc họ đúng).

### E3-DEV-SCREEN (S2, sau E0–E2)
- 8 task dev: 4 screen V3 (moneyball, bike_sharing_dc, diamonds, wind_ireland) + 3 task D4 (house_prices_ames,
  employee_salaries, qsar_tid_11) + california_housing (B3 đã dùng — dev, không confirm).
- n {1000, 5000, full ≤ 20k} × 5 rep. Arms bảng §2.
- Gate: (1) median CRB/LGB_S ≤ 1.00, không task nào > 1.02; (2) CRB < LGB_S với paired CI trên ≥ 3/8 task;
  (3) **CRB vs LGB_full**: mean log ratio ≤ +.01 (chi phí giữ V được bù) — nếu chỉ (1)(2) pass mà (3) fail →
  INCONCLUSIVE, chuyển sang F1 (crossfit-cert) trước khi confirm; (4) runtime CRB ≤ 3× LGB_full.
- Báo cáo: bước theo họ, chứng nhận vs uncertified (lesion), refit.

### E4-CONFIRM (S4, một lần mở)
- Task chưa dùng: mercedes_benz (4,209 × 376), allstate_claims (188k × 130, subsample 20k) + 2 task OpenML mới
  chọn bằng metadata-only scan (licence rõ, n ≥ 2,000, regression, không leakage, chưa dùng ở V1–V4).
- Freeze: code hash, F config, α, val_frac, families, splits, threshold. 10 rep.
- Gate: harmful Wilson upper ≤ .05 trên toàn bộ unit; CRB ≤ LGB_S ở ≥ 3/4 task (median); báo cáo vs LGB_full.

## 4. Mở rộng (ideas, mỗi cái có S1 nhỏ, độc lập)

### F1 — Cross-fit certification (thu hồi dữ liệu V)
Đổi vai S/V (2 hoặc 3 fold), mỗi fold cho một e-process; gộp bằng **trung bình e-value** (hợp lệ cho bất kỳ phụ
thuộc nào). Dự đoán = trung bình các base fit trên từng S + bước được chứng nhận chung. Kỳ vọng: gần LGB_full về
dữ liệu, vẫn giữ chặn α. S1: 4 task dev + 400 perm unit (dùng chung E1). Gate: any-step upper ≤ .05 và
CRB-crossfit vs LGB_full mean log ≤ 0. Prior art cần kiểm: e-value merging (Vovk & Wang), cross-fitting.

### F2 — Kiểm toán mô hình có chứng nhận (certified model audit)
Dùng **họ bước nào được chứng nhận** làm chẩn đoán: "LGB bỏ sót tương tác (xi,xj)", "bỏ sót xu hướng tuyến tính
theo xk". Mỗi giả thuyết là một e-value; kiểm soát FDR bằng **e-BH**. Output: danh sách phát hiện có FDR ≤ q.
S1: synthetic với cấu trúc thiếu biết trước (E2) → FDR thực ≤ q, power theo n. Ứng dụng: debug mô hình sản xuất.

### F3 — Hiệu chỉnh online sau triển khai (drift)
Base đóng băng sau deploy; dữ liệu mới đến tuần tự → e-process anytime-valid chứng nhận hiệu chỉnh
(CONST/LIN theo thời gian, SHAPE theo feature) khi có drift. So với: retrain định kỳ, ADWIN, không làm gì.
S1: wind_ireland / bike_sharing_dc theo thời gian (có thứ tự tự nhiên) + drift tổng hợp (mean shift, slope shift).
Gate: false-correction rate khi không drift ≤ α (anytime); độ trễ phát hiện; loss sau drift.

### F4 — Phân loại (log-loss)
CRB với logit residual, loss log-loss/Brier. Null perm như E1; 4 task phân loại OpenML (metadata scan).
Gate tương tự E1/E3. Lý do: mở rộng phạm vi claim "model-agnostic".

### F5 — Chứng nhận chọn memory/base (sửa D4)
Ứng viên {isotropic B0, ARD M2, LGB, Ridge}; chọn trên S bằng OOF, rồi chứng nhận "ứng viên tốt hơn mặc định"
trên V. Trên qsar, phải giữ mặc định thay vì ARD. CPU, rẻ. S1: 7 task D-track, gate: không task nào > 1.02 vs
mặc định, gain ≥ 2% ở ≥ 2 task.

### F6 (tùy chọn, GPU) — CRB trên TabPFN
Base TabPFN-3.5 (RTX PRO 6000, chỉ khi E3 PASS). n ≤ 10k. Câu hỏi: foundation model có bỏ sót cấu trúc mà
chứng nhận nhặt được không. Do hàng đợi RTX chiếm ~66% thời gian, gộp thành **1 kernel dài** (≥ 30 phút chạy).

## 5. Stages, waves, phụ thuộc

| Wave | Jobs | Phụ thuộc |
|---|---|---|
| W0 | V4-R0-PRIOR (prior art: certified/safe model updates, e-values for model comparison, validation-based boosting, e-BH), V4-R0-DATA (metadata scan task confirm + phân loại; khóa danh sách untouched) | — |
| W1 | E0 → (E1, E2) ; F5-S1 | E0 trước E1/E2 |
| W2 | E3 ; F1-S1 ; F2-S1 ; F3-S1 ; F4-S1 | E3 sau E1+E2; F1/F2 sau E1 |
| W3 | E4-CONFIRM ; F1/F2 confirm nếu PASS ; F6 nếu E3 PASS | — |

Stop rules (giữ V3): leakage/hash mismatch → STOP; null Wilson upper > ngưỡng → FAIL method; S2 không lặp S1 →
không confirm; confirmation fail → giữ kết quả âm. Protocol khóa sha256 trong `research_v4/LOCKS.txt` trước run.

## 6. Tài nguyên & vận hành

- Kaggle CPU, 2 acc (e14, e15), 4 worker/kernel; quy tắc QUEUED > 10 phút → hủy và đẩy lại; chỉ báo tiến độ /
  kết quả / cần giúp.
- Ước lượng (từ runtime V3: EGC ~10–15 s/unit ở n=2000): E1 600 unit ≈ 2 kernel × 1 h; E3 ≈ 8 task × 3 n × 5 rep
  × 6 arm ≈ 2 kernel × 2 h; F-ideas mỗi cái ≤ 1 h. Tổng W1–W2 ≈ 10–12 kernel-giờ CPU, không cần thêm acc.
- GPU: chỉ F6; cần acc có RTX đã chấp nhận luật cuộc thi (e14/e15 chưa có — sẽ báo khi tới).
- Dữ liệu: OpenML restore + hash (như V3); task confirm không được tải cho tới E4.

## 7. Deliverables mỗi job
protocol.md (khóa trước) · raw JSONL append-only (giữ cả failure) · analysis script khóa trước kết quả ·
tables · verdict.json · REPORT.md ngắn · Kaggle logs · cập nhật `research_v4/STATUS_V4.md` và paper-claim ledger.

## 8. Rủi ro chính
| Rủi ro | Giảm thiểu |
|---|---|
| LGB đã fit hết cấu trúc → CRB không bao giờ bước (an toàn nhưng vô ích) | E2 positive control; F1 thu hồi dữ liệu; báo cáo đúng là kết quả âm |
| Giữ 40% cho V làm F yếu hơn LGB_full | Gate (3) E3; F1 cross-fit |
| OOF residual của cây quá lạc quan (cây ghi nhớ) | OOF K-fold bắt buộc; test leakage E0 |
| Novelty thấp (gần early-stopping/validation boosting) | W0 prior art; claim tập trung vào bảo đảm α + audit (F2) + online (F3) |

## 9. Amendments sau V4-R0-PRIOR (2026-12-14, trước mọi run)
- A1: E3 thêm arm **SCST** (ScoreStop, arXiv 2606.02740: score test tiệm cận trên hướng residual kế tiếp, dừng theo
  ngưỡng cố định) — so chứng nhận tiệm cận vs anytime-valid.
- A2: F2 thêm baseline **RPT** (residual prediction test, Shah & Bühlmann 2018; Janková et al. 2020) cùng α.
- A3: F3 thu hẹp: hiệu chỉnh *prespecified* đã là prior art (Choi, arXiv 2608.08174; label shift 2606.14028);
  đóng góp chỉ khi hiệu chỉnh được học online (predictable) mà vẫn anytime-valid.
Chi tiết: `research_v4/jobs/V4-R0-PRIOR/NOVELTY_MATRIX_V4.md`.
- A4 (sau E0, trước mọi run E): gate (4) của E3 đổi thành runtime CRB ≤ runtime LGB_tuned (Optuna 30 trial × 3-fold
  CV); "≤ 3× LGB_full" không thể đạt vì CRB cần ≥ 16 lần fit base (E0 đo: 12–33× LGB_full).

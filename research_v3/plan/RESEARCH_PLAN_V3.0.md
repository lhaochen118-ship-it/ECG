# ECG / EGC — RESEARCH PIVOT & EXPERIMENT PLAN V3.0

**Ngày audit:** 14-12-2026  
**Repository:** https://github.com/lhaochen118-ship-it/ECG  
**Branch:** `claude/determined-noether-885alh`  
**Audited HEAD:** `81e58fa25afe404449d16703731689fa3911e628`  
**Trạng thái:** PLAN ONLY — không chạy thí nghiệm mới, không sửa repository, không commit/push.

---

## 0. Quyết định điều hành

Đây là bản đánh giá lại sau khi đọc nhánh nghiên cứu mới nhất, không phải bản sửa tên từ V2.1. V2.1 đã được Agent triển khai; kết quả nằm trong `research_v2/jobs/` và `research_v2/STATE_V2.md`.

**Kết luận:** đưa ARD Memory (X1b-D03R-CHEAP) lên hướng ưu tiên vì đây là tín hiệu thực nghiệm tích cực nhất chưa được xác nhận; thu hẹp DREGA thành bài toán power cho participant-average; thu hẹp M1-ms robustness thành response-contamination study; tạm đóng dependence-aware certification và dừng X2/X3.

Kế hoạch đăng ký **15 jobs** theo 4 wave. Không có dependency cùng wave hoặc dependency chéo giữa các track.

Nguyên tắc:
- Mục tiêu là tìm đóng góp có thể bảo vệ bằng bằng chứng, không hứa hẹn xác suất accept NeurIPS.
- ARD/GP-ARD, aGRAPA, Huber loss và known-envelope dependence corrections đều có prior art. Không gọi chúng là thuật toán mới chỉ vì kết hợp lại.
- Không chạy lại toàn bộ các hướng đã FAIL; không dùng GPU lớn để cứu giả thuyết yếu.
- Không sửa production defaults, không bật orchestrator cũ, không commit/push hoặc đổi branch nếu chưa được chủ dự án phê duyệt.

## 1. Repository state và phạm vi kiểm toán

Nhánh nghiên cứu đang là `claude/determined-noether-885alh`; HEAD được kiểm tra là `81e58fa25afe404449d16703731689fa3911e628`. Commit audit trước V2.1 là `20a19881bab30b8be8dd1ee34b828eeaa3fcde0d`. Commit HEAD mới ghi rõ: V2.1 A5b FAIL, X1b PASS, X3b FAIL.

Nhánh `main` chỉ có handoff archive `ECG_Research_Handoff_V1.2.zip`; không dùng main làm nguồn sự thật cho lịch sử nghiên cứu. Nguồn sự thật hiện tại:
- `CLAUDE.md`, `docs/HANDOFF.md`, `docs/DIRECTION_B_STRONGER_MEMORY.md`
- `research_v1/HANDOFF_RV1.md`, `research_v1/STATE_RV1.md`
- `research_v1/jobs/D03-S/`, `research_v1/jobs/G0-D/dataset_manifest.csv`, `research_v1/lib/tasks.py`
- `research_v2/STATE_V2.md`, `research_v2/plan/BLUEPRINT_V2.1.txt`
- Các job R0, A1–A5b, B1–B2, C1–C3, X1–X3b và các thư viện `research_v2/lib/{mim.py,sdr.py,eproc.py,bsfallback.py}`.

**Ràng buộc vận hành:** `CLAUDE.md` ghi dự án cũ đã dừng theo D-014 và loop `ops/kq.py` phải để OFF. V3.0 là kế hoạch nghiên cứu mới; không tự bật loop cũ.

## 2. Kết quả V2.1 — bằng chứng nào còn giá trị?

| Job | Verdict | Kết quả và quyết định |
|---|---|---|
| R0-REPRO | PASS | D10 4,000/4,000 units bit-identical; D04 Kaggle 640/640 exact. D04 local cross-platform probe sai khác risk tối đa 0.627%, nên exactness chỉ claim theo platform. |
| R0-PRIOR | PASS / novelty_low | A/B/C mechanisms overlap prior art; không có novelty claim tự động. |
| A1 Dual reference | PASS | Incumbent-only misread 36.5–56.7% ở các X-null cells G≥60; dual-reference 0 false FEATURE_SIGNAL; positive-control power 0.80–1.00. Hữu ích về semantics, nhưng hai phép so sánh là intersection-union/direct application của betting tests. |
| A2 Dual estimand | PASS | C-ep/P-ep calibrated; row-naive false rate 18–29%; reversal ΔC=+.175, ΔP≈−.0286 được phân biệt. P-ep low power do Nmax scaling; S5 wrong-cap failure không tái hiện. |
| A3 Power | PASS | aGRAPA tăng power 32.4 pp tại G=100 trong S3; median N80 giảm 22%. aGRAPA là prior art, chỉ giữ làm baseline. |
| A4 Adaptive search | PASS, uninformative_nulls | Nulls không phân biệt được naive negative control; không dùng làm bằng chứng FWER. |
| A5 Real grouped | INCONCLUSIVE | 0/80 xnull false FS, nhưng chỉ 1/4 real tasks đạt practical-effect gate. Không có fresh confirmation. |
| A5b Tight bound | FAIL | Clip losses theo quantile của anchor gây 40/80 false FS; thao tác đổi estimand. Không lặp lại. |
| B1 Robust smoke | FAIL | Không variant robust tổng quát nào pass; Huber chỉ giúp ở joint-contamination regime. |
| B2 SDR baselines | PASS | M1/SMAVE MSE ratio 0.46 (CI 0.27–0.80) trong contamination, nhưng chỉ 12 paired cells. |
| C1/C2 | PASS | D10 mất calibration dưới between-group dependence; known-envelope corrections gần/direct prior art. |
| C3 Temporal real | FAIL | Route 2 calibrated 4 tasks nhưng thắng block baseline chỉ 1/4. |
| X1b ARD Memory | PASS | M2 beats B0 8/8; mean RMSE −13.1%; runtime 1.10× B0; 4 tasks × 2 sample sizes × 3 reps. Chưa confirmation. M2 beats LightGBM 6/8 và M1 3/8. |
| X2 Recency | FAIL | Recency thắng 2/4 tasks; gain bị bike_sharing chi phối. Dừng. |
| X3/X3b Detect/Restore | FAIL | Chỉ thắng 1/4 drift streams. Dừng. |

**Các sửa đổi phương pháp bắt buộc trong V3.0**
1. Dùng Wilson 95% **upper bound** ≤ 0.05 để khẳng định calibration, hoặc tiêu chí sequentially-valid tương đương; không chỉ dùng Wilson lower bound ≤ 0.05.
2. X1b 8/8 là screen nhỏ 24 task/split units, 3 reps; chưa đủ để claim generalization.
3. B1 cũ thay đồng thời X và Y; không chứng minh riêng response robustness.
4. A5b clipping theo anchor quantile làm đổi estimand.
5. Không mặc định mọi `partition=confirm` đều untouched; phải kiểm tra repo-wide usage trước khi mở labels.

## 3. Chuyển hướng V3.0

| Track | Câu hỏi | Vai trò | Trạng thái |
|---|---|---|---|
| D — ARD Memory & EGC | ARD geometry có ổn định trên task mới? Residual learner G có bổ sung thông tin ngoài ARD memory không? | Primary | Có tín hiệu X1b; chưa xác nhận; ARD đơn thuần là prior art. |
| A — Participant-average CS | Có thể tăng power anytime-valid inference cho ΔP khi N_g informative mà không dùng cap sai hoặc đổi estimand? | Secondary | A2 valid nhưng low-power; A3 known baseline; A5 inconclusive. |
| B — Response contamination | M1-ms robust thật với Y-outliers hay kết quả B2 do joint X/Y contamination, restarts hoặc early stopping? | Independent | B1 broad FAIL; B2 có tín hiệu joint contamination. |
| C — Between-group dependence | Có correction mới hơn known-envelope/beta-mixing direct corollaries và đủ power trên temporal data? | Archived | C3 FAIL; không cấp ngân sách mới. |

Track D không được gọi ARD GP là mới. Novelty candidate chỉ tồn tại nếu EGC residual-complementarity, một thuật toán học metric có bảo đảm mới, hoặc kết quả lý thuyết mới vượt prior art. Track A chỉ lên paper track nếu vượt novelty audit của empirical-Bernstein/Catoni/self-normalized CS. Track B phải tách response-only và covariate-only.

## 4. Progressive validation protocol

| Stage | Quy mô | Mục đích |
|---|---|---|
| S0 Correctness | 20–50 toy cases, unit tests, leakage/filtration checks | Bắt buộc; không kết luận hiệu năng. |
| S1 Cheap screen | 300 null reps/cell; 200–300 alt reps; 3–5 ML seeds | Loại giả thuyết sai; screening only. |
| S2 Medium | 2,000 null reps/cell; 500 alt reps; 5–10 seeds | Calibration, power, robustness, CI. |
| S3 Large | 10,000 reps cho 2–4 null cells trọng yếu; 2,000 alternatives | Chỉ scale cell có ý nghĩa và qua S2. |
| S4 Fresh confirmation | 2–4 untouched tasks; code, threshold, split hash khóa trước | Confirmation độc lập; không tuning. |

S1 không phải confirmation. Mọi test family phải khai báo alpha allocation/FWER trước. Mỗi method phải ghi assumptions. Không dùng cùng group để fit và score. So sánh baseline bằng paired splits/seeds, báo effect size + CI.

---

# 5. Track D — ARD Memory & EGC Integration (primary)

X1b dùng ARD length scales fit bằng GP marginal likelihood trên subsample 800 hàng, 50 Adam steps; sau đó dùng ARD kernel cho KRR. Trên 8 screen cells, M2 tốt hơn B0 cả 8, mean RMSE −13.1%, runtime ratio 1.10, peak khoảng 1.08 GB. Nhưng chỉ 3 reps/cell; M2 tốt hơn M1 3/8 và LightGBM 6/8.

### D1-ARD-REPRO
- Re-run: moneyball, bike_sharing_dc, diamonds, wind_ireland × n_train {500, 5000} × 3 registered reps × B0/M1/M2/LGB.
- 0 implementation failures; summary phải khớp X1b trong tolerance đã khóa. Nếu lệch lớn, truy nguồn seed/preprocessing/LOO lambda.
- Không mở confirmation partition.

### D2-ARD-STABILITY
- S1: cùng 4 screen tasks × n {500,5000} × 3 reps; arms B0, M1, M2-400/25, M2-800/50, M2-1200/75, LGB.
- Chỉ ba mức budget; không sweep learning-rate/steps dày.
- Thêm 3 GP subsample seeds cho M2-800/50 ở 2 task đại diện (một gain lớn, một gain nhỏ); đo dispersion của length scales, RMSE và runtime.
- Metrics: per-task RMSE; ratios vs B0/M1/LGB; time ratio; peak RAM; length-scale dispersion; numerical failures.
- Gate: M2 thắng B0 ≥6/8 cells, paired CI hỗ trợ gain, runtime ≤1.5× B0, memory ≤2 GB; đồng thời phải có Pareto justification so với M1 (nhanh hơn đáng kể hoặc accuracy không kém quá 2%).

### D3-ARD-EGC-INTEGRATION
- Screen partition only; tasks trên; n_train {500,2000}; 3 reps.
- Compare B0 memory-only, M2 memory-only, EGC(B0), EGC(M2), LightGBM.
- Cùng S/V split. Fit preprocessing, ARD length scales, memory weights và G chỉ trên S. y_V không được dùng chọn length scales/candidate/residual model.
- Ghi exact decomposition: F, residual proposal G, final F+G; số bước G được chứng nhận; residual gain; lesion; no-op/refit equivalence; runtime/memory.
- Controls: X-null/permuted labels, redundant candidate, no-residual signal; positive control có nonlinear residual mà ARD memory không fit.
- Gate: EGC(M2) không tệ hơn M2 memory-only quá 1% median RMSE; gain ≥2% trên ít nhất 2/4 tasks hoặc positive-control regimes; null/redundant false consolidation dưới alpha theo upper CI. Nếu G không thêm giá trị, dừng EGC integration.

### D4-ARD-FRESH-DEV
- Chọn 3–5 regression tasks chưa dùng để tune ARD M2. Bắt đầu bằng metadata-only scan của G0-D confirm partition; candidates có thể gồm employee_salaries, electricity_prices_icon, house_prices_ames, allstate_claims và task khác, nhưng chỉ dùng nếu repo-wide usage audit xác nhận labels chưa mở cho ARD/M2.
- Nếu không đủ 3 tasks sạch, tìm task mới trên OpenML với licence rõ, n≥1,000, target hợp lệ và không leakage.
- Protocol: M2 budget được D2 chọn, M1, B0, LGB; 5 split seeds; train sizes 500/2000/5000 khi task cho phép. Dùng metric manifest (RMSE hoặc MAE), không gộp metrics.
- Gate: M2 thắng B0 ≥70% task-size cells; paired CI hỗ trợ; không task nào suy giảm >5% median; runtime ≤1.5× B0; có Pareto advantage với M1/LGB.

### D5-ARD-SCALABILITY — Nyström/RFF
- Chỉ chạy nếu D2 và D3/D4 có tín hiệu. Không gọi Nyström/RFF là novelty.
- S0: exact M2 vs approximate M2 ở n≤5,000.
- S1: n∈{5,000,20,000}; landmarks/features m∈{256,512}; 3 seeds; so Nyström và RFF ở 2 budget.
- S2: giữ phương pháp tốt nhất; n∈{20,000,50,000}; m∈{512,1,024}; 5 seeds.
- Gate: RMSE degradation ≤3% so exact M2 ở n≤5k; ở n≥20k giảm runtime/memory ≥3× với loss tăng ≤5%.

### D6-ARD-CONFIRM
- Chọn 2–4 tasks chưa dùng development; freeze code, preprocessing, budget, kernel, lambda rule, seeds/splits, hashes và thresholds.
- Một lần mở test; không sửa phương pháp sau khi xem kết quả.

---

# 6. Track A — Participant-average confidence sequences

Với S_g=Σ_i d_gi, N_g là group size, ΔP=E[S_g]/E[N_g]. Test ΔP≤c tương đương E[S_g−cN_g]≤0 vì E[N_g]>0. P-ep hiện tại scale bằng Nmax(L+|c|), hợp lệ khi N_g≤Nmax biết trước nhưng low power nếu Nmax lớn hơn kích thước nhóm thường gặp.

| Method | Assumption | Mục đích |
|---|---|---|
| P-ep bounded Nmax | N_g≤Nmax biết trước; row gain bounded | Baseline. |
| Empirical-Bernstein CS | Đúng boundedness/variance process; variance handling predictable/hợp lệ | Giảm penalty khi variance thấp. |
| Catoni/robust mean CS | Finite variance hoặc moment bound nêu rõ | Heavy-tail, không clip tuỳ tiện. |
| Joint ratio CS | Confidence region cho E[S], E[N]; E[N] có lower bound dương | Inversion cho ΔP. |
| aGRAPA on cluster mean | Bounded cluster-average increment | Baseline cho ΔC, không gán nhầm sang ΔP. |

### A1-PARTICIPANT-CS
- S0: viết theorem cho từng candidate trước code; nêu boundedness, predictable variance/mgf, filtration, alpha allocation, E[N]>0. Nếu chỉ direct application của known CS, ghi engineering-only.
- Designs: balanced N=10; reversal N∈{5,100}; truncated lognormal N≤200; truncated Zipf N≤100; unbounded/sub-exponential N với tail envelope biết trước; unknown-tail negative control.
- S1: G∈{50,100}; 300 null / 200 alternative reps; so P-ep, EB-CS, Catoni CS, joint-ratio CS.
- S2: top 2 methods; G∈{100,200}; 2,000 null / 500 alt reps; nullC, nullP, reversal, equal-effect.
- S3: 10,000 reps cho 2 null cells khó nhất; 2,000 alternatives.
- Metrics: false rejection, power, CS coverage/width, stopping G, sign recovery.
- Gate: Wilson 95% upper bound ≤0.05 mọi null; đúng sign trong reversal; power tăng ≥10 pp tại G=100/200 hoặc CS width giảm ≥20% so P-ep mà coverage không giảm.

### A2-GROUPED-REAL / A3-GROUPED-CONFIRM
- Candidate datasets: wine_reviews (winery; deduplicate 9,983 exact duplicates; CC BY-NC-SA), fifa22_wage (club; CC0; league dependence), physionet_sepsis (patient; chỉ dùng sau xác minh licence PhysioNet và hospital-level dependence).
- Không giả định group independence chỉ vì có group_id. Nếu cùng chia sẻ hospital/league/region/time shocks, phải mô hình higher-level blocks hoặc loại khỏi exact-iid claim.
- A2: 20 development group splits/task; ≥200 X-null/randomization units để đánh giá false FEATURE_SIGNAL; báo ΔC/ΔP riêng, worst-group, subgroup harm và group-size-risk association.
- A3: 2–4 untouched grouped tasks; không dùng Parkinson/NBA/corporate-credit/US-crime làm fresh confirmation vì đã dùng trong A5.

---

# 7. Track B — M1-ms response-contamination robustness

B1 cũ thay đồng thời X và Y trên 1% training rows. Vì vậy, nó không cô lập response robustness.

| Scenario | Can thiệp training | Test |
|---|---|---|
| B-S0 clean | Không contamination | Clean |
| B-S1 Y-only | X giữ nguyên; y trên η rows bị ±κσ shift | Clean |
| B-S2 X-only | X trên η rows có leverage/outlier; y theo cơ chế đã định | Clean |
| B-S3 joint | X và Y cùng bị thay như B1 cũ | Clean |
| B-S4 t3 | X/noise có tail t(3), không gross replacement | Clean |

### B1-RESPONSE-CONTAM
- S0: test generator bảo đảm Y-only không đổi X; X-only không sửa Y; joint tái tạo B1 cũ.
- S1: n∈{512,1024}, d∈{20,50}, rank k=2; η∈{1%,5%}; κ=10σ; 3 seeds; arms R0 M1-ms, R2 Huber, SMAVE, RMAVE, MLP-OPG, LightGBM.
- S2: chỉ giữ tối đa 2 regimes có signal; n∈{2048,4096}, d∈{50,100}; 5–10 seeds; arms rút gọn.
- Metrics: MSE, MAE, Huber risk, subspace capture, clean-risk degradation, divergence, runtime, peak RAM.
- Gate: M1-ms hoặc variant thắng strongest baseline trong ≥2 response-only regimes với paired 95% CI hỗ trợ; clean-risk degradation ≤5%; không divergence. Nếu chỉ joint contamination thắng, claim phải giới hạn ở joint contamination.

### B2-M1-MECHANISM
- One-factor-at-a-time: 1 vs 5 restarts; fixed vs selected rank {1,2,4}; early stopping vs fixed steps; MSE vs Huber head.
- Hai stress cells, n=512/1024, d=20/50, 5 seeds. Không full factorial nếu không có lý do.
- Gate: xác định ít nhất một cơ chế ổn định; nếu không, dừng B.

### B3-SEMISYNTH-REAL / B4-ROBUST-CONFIRM
- B3: 3 real regression datasets mới, inject contamination vào training targets only, clean test. Không dùng datasets đã chọn cho Track D.
- B4: 2–4 untouched datasets; freeze contamination rate, magnitude, seeds, preprocessing, methods và metrics.
- Không tuyên bố robustness trên dữ liệu tự nhiên nếu chỉ inject synthetic outliers.

---

# 8. Track C và hướng phải đóng

| Hướng | Bằng chứng | Quyết định |
|---|---|---|
| C dependence-aware | D10 false promotion 15.5–23.5% trong dependent nulls; route2 calibrated 4 temporal tasks nhưng thắng block baseline 1/4; C3 FAIL. | Đóng; không chạy C4. Chỉ mở lại khi có theorem/algorithm mới hơn known-envelope/beta-mixing và power hypothesis rõ. |
| X2 recency | R1 thắng 2/4; gain bị bike_sharing chi phối. | Dừng, không confirmation. |
| X3/X3b | Detect/flush/restore thắng 1/4 drift streams. | Dừng. |
| A4 adaptive search | Nulls không informative vì negative control cũng không false-promote. | Không scale. |
| A5b tight bound | Clipping anchor-quantile làm đổi estimand. | Cấm lặp lại. |
| B1 broad robust | Không variant broad nào pass. | Chỉ giữ contamination separation. |

---

# 9. Wave schedule — 15 jobs

| Wave | Jobs | Count | Rule |
|---|---|---:|---|
| W0 | R0-REPO-AUDIT; R0-PRIOR-UPDATE | 2 | Độc lập; phải hoàn tất trước W1. |
| W1 | D1-ARD-REPRO; D2-ARD-STABILITY; A1-PARTICIPANT-CS; B1-RESPONSE-CONTAM; B2-M1-MECHANISM | 5 | Năm jobs độc lập sau W0; CPU-first. |
| W2 | D3-ARD-EGC-INTEGRATION; D4-ARD-FRESH-DEV; D5-ARD-SCALABILITY; A2-GROUPED-REAL; B3-SEMISYNTH-REAL | 5 | D3/D4/D5 sau D1+D2; A2 sau A1; B3 sau B1+B2. |
| W3 | D6-ARD-CONFIRM; A3-GROUPED-CONFIRM; B4-ROBUST-CONFIRM | 3 | Chỉ confirm track đã PASS W2. |
| Total | Registered jobs | 15 | C archived; không có C job trong V3.0. |

Dependency:
```text
W0: R0-REPO-AUDIT       R0-PRIOR-UPDATE
             \             /
              \           /
W1: D1-ARD-REPRO  D2-ARD-STABILITY   A1-PARTICIPANT-CS
    B1-RESPONSE-CONTAM  B2-M1-MECHANISM

W2: D3-ARD-EGC-INTEGRATION   D4-ARD-FRESH-DEV   D5-ARD-SCALE
    A2-GROUPED-REAL (from A1)
    B3-SEMISYNTH-REAL (from B1+B2)

W3: D6-ARD-CONFIRM   A3-GROUPED-CONFIRM   B4-ROBUST-CONFIRM
```
Không có same-wave edges, không có cross-track edges. Một track fail không chặn track khác.

## 10. Stop rules và resource policy

| Tình huống | Hành động |
|---|---|
| Correctness/leakage/filtration/hash mismatch | STOP; không scale; sửa S0 và khóa protocol mới. |
| S1 positive control không có power | STOP hoặc sửa hypothesis trên development only; không tăng n để tìm significance. |
| Null calibration Wilson upper >0.05 | FAIL method; power cao không cứu được. |
| Variant dominated về accuracy/runtime | DROP; không tune dày. |
| Prior art = identical/direct corollary | Engineering only; không claim novelty theorem. |
| S2 không replicate S1 | FAIL/INCONCLUSIVE; không chuyển fresh confirmation. |
| Confirmation fail | Giữ negative result; không sửa threshold rồi gọi lần chạy mới là confirmation. |

Resource:
- CPU-first cho A/D/B. GPU chỉ khi benchmark chứng minh neural baseline/large scale cần GPU.
- Không xin thêm Kaggle accounts trước measured wall-time S1.
- Batch-size fallback chỉ khi OOM; ghi batch size và số lần fallback.
- Giữ invariants: S/V tách trước; memory/proposal không đọc y_V; no-op/refit equivalence; bound phải bảo toàn estimand; alpha/multiplicity khai báo trước.
- Không bật `ops/kq.py` loop cũ. Manual Kaggle workflow chỉ sau phê duyệt; tuân thủ CLAUDE.md và bảo mật aliases/secrets.

## 11. Deliverables mỗi job

1. `protocol.md` khóa trước run: hypothesis, cells, null/alternative, seeds, splits, metrics, thresholds, kill criteria, resource cap.
2. Raw JSONL append-only; giữ failed/aborted units; analysis script; tables/plots; `verdict.json` (PASS/FAIL/INCONCLUSIVE/BLOCKED); report ngắn.
3. Provenance: branch, commit, code/environment hash, dataset/license/version/hash, split hash, model hash, seeds, unit IDs, runtime, peak RAM/VRAM.
4. Báo cáo ngay sau mỗi job: exact cases, failures, primary metric + CI, verdict, compute và next permitted jobs.
5. Paper-claim ledger: evidence ref, prior-art status, theorem status, experiment status, scope limitation.

## 12. Agent start prompt — chỉ thị cốt lõi

Đọc PDF V3.0, registry, dependency graph và audit summary. Xác nhận remote HEAD trước khi chạy; nếu HEAD thay đổi, đọc diff và ghi SHA mới.

Chạy W0 trước, sau đó 5 jobs W1 độc lập. W2/W3 chỉ theo dependency graph. Giữ D/A/B độc lập; C, X2, X3 archived.

Không claim ARD, aGRAPA, Huber, beta-mixing correction hoặc known-envelope betting là novelty tự thân. Không lặp A5b clipping. Không gọi B1 cũ là response-only. Không dùng Wilson lower bound thay Wilson upper bound để khẳng định calibration.

Không sửa production defaults, không bật loop cũ, không commit/push/đổi branch khi chưa được chủ dự án phê duyệt. Báo cáo ngay sau từng job.

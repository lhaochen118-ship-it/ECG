# DECISIONS (ECG / EGC v2.0)

Format: knowledge/templates/decision_log.md. Newest last. Agent decisions inside the pre-registered plan are
marked "agent (plan rule)"; anything that changes research direction needs the owner.

## D-001 — Wave-1 jobs J1.1–J1.4, J1.6 run on the Claude container, not Kaggle (2026-12-11, agent)
- Evidence: measured with the optimized code — J1.1 3 s, J1.2 (600 fits) 305 s, J1.3 23 s, J1.4 50 s, J1.6 ~60 s
  on 4 vCPU. A Kaggle session needs minutes of queue + boot (QR-A01: CPU queues on RTX-entered accounts can stall).
- Rule touched: quy_tac_toi_uu T9 / quy_tac_van_hanh §5 ("> 10 min not local"): every job here is < 10 min and
  writes per-unit rows (resumable), so the container-restart risk (QL-B13) is bounded.
- Everything heavier (J1.5 onward, all GPU) goes to Kaggle via ops/kq.py.

## D-002 — J1.5 dataset versions = OpenML-CTR23 (study 353) (2026-12-11, agent)
- concrete 44959, airfoil 44957, energy_efficiency 44960 (target heating_load; OpenML ignore-attribute
  cooling_load dropped: second target = leakage), abalone 44956, wine-quality -> white_wine 44971 (CTR23 has no
  combined set), california_housing 44977 subsampled to 5000 rows with seed 2026.
- ids, ARFF md5 and processed sha256 frozen in bench/datasets_manifest.json BEFORE any J1.5 run (plan §20.2).

## D-003 — Speculative execution (launch timing only) (2026-12-11, agent)
- A job whose gate is still unknown may start in an idle slot if marked `spec` in ops/plan.json. Its rows are
  accepted only if the gate later PASSes and the rows' defaults_hash/code_sha equal the accepted ones
  (results/<job>/status.json provenance); otherwise they are discarded and the job reruns. No result is read
  before its gate is decided. Rationale: T10 (do not wait for the whole wave), boot latency dominates.

## D-004 — Default memory.novelty_gate: true -> false (2026-12-11, agent (plan rule I6, J1.4))
- J1.4 (5 seeds, n=2000, SYN-MIX/SYN-SHIFT): familiarity=True changed extrapolation RMSE by +2.1 % (shift 0.25)
  and +2.9 % (shift 0.5), in-support -0.7 %. Pre-registered success: extrapolation -10 % or better. -> NOT_SUPPORTED.
- Plan: "J1.4 không chặn; quyết định mặc định familiarity" -> default novelty_gate=false
  (configs/egc_default.json, defaults hash f3ea541fbf42). Logged per invariant I6.
- Consequences: J1.5 and every later job use the new default; J1.2 (validity) is re-run under the new default as a
  confirmation (results/confirm/J1.2_D004) — validity does not depend on the gate, the re-run checks the code path.

## D-005 — Default beta stays 0.5 (2026-12-11, agent (plan rule, J1.6))
- J1.6: beta=0.5 better in support (0.611 vs 0.618) but worse out of support (0.773/1.035 vs 0.742/1.009) than
  beta=0 -> MIXED. Pre-registered failure ("beta=0 wins both") not met -> keep beta=0.5. Recorded as mixed evidence
  for H07. J1.6 ran with novelty_gate=true (old default; OFAT around the defaults of that time).

## D-006 — G1b FAIL -> Go-CLS framing dropped from the scientific claims; J3.6 cancelled (2026-12-11, plan rule)
- J1.3: mean certified steps sigma 0.5/1/4 = 14.4 / 17.6 / 0.0 (not monotone); EGC <= EGC-path at sigma=4 holds.
- Pre-registered G1b consequence (plan §1387, §1404): keep EGC as a technical method, drop the Go-CLS claim,
  cancel J3.6. J1.7, J2.3, J2.7 still run (triggered by J1.3 regardless). Reported as run (negative result kept).
- Owner informed; reversing this needs a new pre-registered job, not a re-analysis.

## D-007 — EGC-TFM: kernel surrogate for proposals, TFM for the certified joint system, telescoped columns (2026-12-11, agent)
- Proposals (ranking, eta, OOF stopping curve) use the per-fold kernel memory (S only -> I1/I2 hold); the
  certificate on V, the reference f0 + F_TFM and every prediction use the TFM memory with the general change
  (two in-context calls, §15.3). Cumulative changes telescope, so F is evaluated only at r_0 and the certifier's
  checkpoints (baseline mode: geometric) in ONE batched call. Tests: tests/test_egc_tfm.py (non-linear fake memory,
  equality with step-wise formula 1e-10; y_V does not move the path).
- Why: G1d needs cost <= 10 x TFM; full TFM proposals would need thousands of in-context calls per fit.
- Smoke (CPU, n=300, before telescoping): 0-step diff vs stock TFM 4.5e-5 (<= 1e-4), cost 46x (35 columns).
  After telescoping: ~log2 T + 4 columns. G1d cost is judged on the GPU run.

## D-008 — J2.0 datasets: concrete, wine_quality, california_housing (+ SYN-MIX n=10000 on GPU) (2026-12-11, agent)
- "3 bộ của J1.5": smallest / medium / largest of the frozen J1.5 sets. CPU variant (RTX unavailable, plan allows
  CPU with n <= 3000): training rows subsampled to 3000 with a fixed seed; the n=10000 check needs the GPU run.

## D-009 — G1c FAIL on the HGB leg only → pre-registered fail_action: continue (2026-12-11, agent)
- J1.5 (local full run, 150 rows, defaults f3ea541fbf42): EGC not significantly worse than memory-only on 6/6
  (H04 holds), but RMSE(EGC) <= 1.1 x HGB only on 3/6 (airfoil 1.22, concrete 1.19, energy 1.26) → G1c FAIL.
- EXECUTION_PLAN G1c fail_action: "Nếu vi phạm H04: dừng, sửa. Nếu chỉ thua HGB: vẫn chạy J2.0 (TFM thay kernel)
  nhưng ưu tiên D20/D21". H04 is not violated → J2.0 proceeds; the other G1c dependants (J2.2, J2.3, J2.6) measure
  EGC against its own memory/ablations, not against HGB, so they also proceed (recorded in
  state/gate_decisions.json, read by ops/kq.py). D20/D21 move up in priority. The reduce code is unchanged; the
  gate is reported as FAIL everywhere.
- The Kaggle shard J1.5-s0of2 (queued on e01) is dropped: the local run covers all 30 units.

## D-010 — J2.6 protocol (locked before any J2.6 result on real data) (2026-12-11, agent)
- Data: OpenML-CC18 binary tasks, n <= 5000, numeric features only, no missing values: wdbc 1510,
  blood-transfusion 1464, diabetes 37, qsar-biodeg 1494, banknote 1462, spambase 44 (sha256 in the manifest);
  positive class = minority class. 5 stratified 80/20 splits.
- EGCClassifier per §15.8: memory = kernel ridge on w = clip((y-p)/max(p(1-p),0.05), ±4); Δ_η = ηh + W[w(G+ηh)-w(G)]
  (η by golden section on [0,2]); certification with clipped log-loss, B = M + γ. Blocks fit y - p (ECL v1
  log-loss default); the Newton-target alternative was tried on a synthetic smoke only (made larger M, no gain)
  and is kept as an option, not used.
- H18 rule: SUPPORT iff EGC log-loss not significantly worse than memory-only (bootstrap CI over splits) on 6/6.

## D-011 — TabArena lists frozen (bench/frozen_lists.json) before J2.1 (2026-12-11, agent)
- Rule of plan §20.2 applied literally (regression or binary, n <= 50 000, d <= 200, random with seed 2026 from
  TabArena-v0.1 → 35 eligible). One addition, from J3.2's own definition ("bộ dữ liệu chưa từng dùng khi phát
  triển"): the 10 holdout sets are the first 10 of the seeded order that were NOT used in J1.5/J2.6; dev = the next
  20. Result: holdout is all binary classification (by chance), dev = 12 binary + 8 regression.
- Preprocessing for TabArena sets: nominal features → ordinal codes (sorted levels, NaN for missing) so d stays
  <= 200; same matrix for every method.

## D-012 — J2.1/J3.2 protocol (locked by commit before any J2.1/J3.2 run) (2026-12-11, agent)
- Binary sets: EGC-TFM classifier = EGCClassifier (§15.8) with F = TabICL v2 *regressor* in-context on the working
  residual w (ecl/egc_tfm_clf.py), telescoped like regression. Its 0-step system is NOT the stock TabICL classifier
  (no offset input exists), so the "never worse than TFM" certificate is relative to f0 (+) F; the stock TabICL v2
  classifier is the TFM baseline in the G2/G3 comparison (stated in the report as a limitation).
- Regression sets: EGCTFM (0-step refit predictor == stock TabICL v2 on all training rows).
- Splits: test 20% (cap 5000, stratified for binary), regimes {500, 2000, 10000} ∩ pool, 3 seeds; G2 rule = per
  dataset bootstrap CI over regimes x splits of the relative difference vs TFM (see J2_1.py docstring).
- CatBoost is run only if importable in the image (not shipped offline); otherwise skip rows are recorded. TabPFN-2.5
  not used until the owner accepts its licence (TabICL v2 only).
- J3.2 = same module with the holdout list (experiments/jobs/J3_2.py), different split seed base.

## D-013 — G1d FAIL → kernel arm in J2.1/J3.2 (2026-12-11, before any J2.1/J3.2 row exists)
- G1d (J2.0 on RTX, n ≤ 10000) FAIL on two independent legs: cost ratio EGC-TFM/TFM 8.3–43.5 (> 10 on concrete 11.7,
  syn_mix n=10000 43.5, california 16.5, wine 16.2) and diff ≤ 1e-4 absolute (california 1.30 abs ≈ 3e-5 relative;
  units issue flagged to the owner, rule NOT changed). The cost leg fails whichever way the threshold is read.
- Pre-registered fail_action applies: "use the kernel memory in J2.1 and narrow the claim". J2.1/J3.2 get an extra arm
  (job_cfg arm="kernel", method "EGC" = kernel-memory EGC, plus "EGC-cert"), run on Kaggle CPU (J2.1k/J3.2k).
  The running EGC-TFM arm is kept and reported as secondary.
- Primary comparison fixed by rule in `J2_1._primary()`: EGC-TFM iff G1d PASS or the owner records
  `{"J2.0": {"proceed": true}}` in state/gate_decisions.json; else kernel EGC. Same G2/G3 thresholds, comparator TFM.
  The owner must decide on G1d BEFORE reading J2.1/J3.2 results.

## D-014 — Dừng sau G2/G3 FAIL (2026-12-11 22:15 UTC)
- J2.1 (G2) FAIL, J3.2 (G3) FAIL ở cả nhánh chính (kernel EGC, D-013) và phụ (EGC-TFM); J3.1, J3.5 FAIL trước đó.
- G3 không thể PASS dù J3.3/J3.7 ra sao → theo fail_action đã đăng ký ("Không công bố") và yêu cầu "chạy xong hết thì
  tự dừng", orchestrator dừng, lịch tự chạy tắt. J3.3/J3.4/J3.7 (báo cáo âm / phân tích lỗi) chờ chủ dự án quyết.

## D-015 — J3.4 failure analysis + H20 scale-up (owner, 2026-12-12; locked before any diagnostic row)
- Owner: "làm J3.4 phân tích lỗi trước. Nhánh nào support như J2.8 (H20) thì tiếp tục chạy."
- J3.4 (`experiments/jobs/J3_4.py`): diagnostic units on all 30 J2.1/J3.2 sets (n = min(2000, pool), same splits,
  3 splits), both arms; residual learnability of each arm's base (additive / ≤2-feature / unrestricted HGB, eta on a
  train-internal holdout), EGC capture at default and val_frac = 0.5, logit-memory gap for EGC-TFM binary.
  Fixed attribution rule in the module docstring (primary: MEM-KERNEL / MEM-LOGIT / TIE; secondary: MEMORY-OPTIMAL /
  NO-LOW-DIM / CAPTURED / V-SIZE / LIBRARY). Supported branches H04/H18 read from existing cells = exploratory only.
- J2.8x (`experiments/jobs/J2_8x.py`): exploratory H20 scale-up, n = 50000 (all methods) and 100000 (EGC-TFM, TFM,
  HGB), RTX e03, cap 3600 s/unit; no gate. Supported H18 continues as the exploratory readout inside J3.4.
- Dead RTX probes on e01/e02 dropped so the orchestrator can finish; loop stops itself when all jobs are final.

## D-016 — EGC-TFMc + J3.3 + J3.7 (owner, 2026-12-12: "Đồng ý. Code rồi chạy đi"; locked before any row)
- EGC-TFMc (`ecl/egc_tfm_clf_offset.py`): binary EGC whose memory is the stock TFM classifier logit, held fixed
  (W = 0, Δ = ηh); leak-free nested cross-fit offsets; 0 certified steps ⇒ refit predictor = stock TFM (tests).
  Evaluated by J2.1c on the 22 binary frozen sets (rule in `experiments/jobs/J2_1c.py`; exploratory, not a gate).
- J3.3 (`experiments/jobs/J3_3.py` + `ops/repro_tables.py`): sampled re-runs of the gate jobs on RTX e03 vs original
  rows (rel 1e-6 CPU / 1e-3 GPU-TFM) + clean-clone table regeneration. Known before running: J1.1–J1.3, J2.0, J3.1,
  J3.5 rows came from uncommitted ("-wip"/"-dirty") code and J1.5/J2.6 from code whose ecl/bench files were
  modified since → VERSION GAPs by rule, so J3.3 cannot PASS; their agreement at HEAD is still reported.
- J3.7 (claims audit) after J3.3, J2.1c, J2.8x: every claim of plan §29 mapped to job + result file.

## D-017 (2026-12-12, chủ dự án) — J3.3 chạy đua nhiều tài khoản
Chủ dự án yêu cầu đẩy J3.3 sang tài khoản RTX khác ngay. J3.3 chạy song song trên e03 (bản gốc), e04–e07 (RTX), e02 (T4, probe T4 DONE).
Luật khoá trước khi có kết quả: bản DONE đầu tiên thắng (dù GPU nào); các bản còn lại bị drop; merge.py J3.3 chỉ trên thư mục raw
của bản thắng. Phần cứng của bản thắng được ghi vào tổng kết (T4 vs RTX có thể làm lệch số TFM vượt 1e-3 → báo như đã chạy).
Thư mục raw của bản thắng đổi tên thành `results/raw/J3.3/J3.3e07-s0of1` (quy ước họ shard `<prefix>-sKofN` của merge.py); nội dung không đổi.

## D-018 — Errata (2026-12-12, agent, kiểm toán tài liệu; không đổi quyết định nào)
- D-005: theo tiêu chí HYPOTHESES (β = 0.5 phải ngoại suy tốt hơn), H07 là BÁC BỎ ở J1.6; "mixed" chỉ là nhãn cho quyết định
  giữ mặc định β = 0.5. J2.2 (novelty_gate = false) cho chiều ngược lại (beta0 ngoại suy +22.7 %) ⇒ bằng chứng về β mâu thuẫn.
- D-013: các giá trị 8.33 và 11.7 là của lần chạy CPU (california, concrete); trên RTX: california 16.53, concrete 9.05,
  wine 16.15, syn_mix 43.54 (> 10 ở 3/4). Kết luận G1d FAIL không đổi.

## D-019 (2026-12-12, chủ dự án) — research_v1: triển khai gói ECG_Research_Handoff_V1.1
Chủ dự án yêu cầu đọc và triển khai kế hoạch trong zip (Wave 0 → Wave 1 → Dxx-D → Wave 3) trong `research_v1/`, tự dựng
môi trường/mạng, chạy tự động ~8 h, tiết kiệm token. Loop cũ (D-014) giữ tắt; Kaggle qua `research_v1/ops/kpush.py`.
Kết quả và bài học: `research_v1/HANDOFF_RV1.md`.

## D-020 (2026-12-13, chủ dự án) — research_v1 Wave 3: D04 và D10
Chủ dự án chọn Wave 3 cho D04 (phương pháp đóng băng M1-ms, D04-D) và D10 (M1 unit-level e-process, D10-S).
Protocol D04-C / D10-C khoá ở 00a08e8 trước mọi lần chạy; chỉ dùng cơ chế/thiết kế mới và partition confirm.
Đính chính kèm theo: lỗi D10-S N05_1to50 là lỗi harness split (S rỗng), không phải lỗi EGC/MAD; sửa ở `research_v1/jobs/G0-B/sim.py`.

## D-021 (2026-12-13, chủ dự án) — quy tắc GPU Kaggle mới (thay "không L4")
1. Acc có L4 x4: ưu tiên L4 x4; code tận dụng tổng 96 GB VRAM / 4 GPU chạy song song; kiểm kỹ trước khi chạy (không lỗi,
   không chỗ chưa tối ưu); QUEUED > 20 phút → huỷ, đẩy lại; 3 lần như vậy không được → đổi acc.
2. Acc không có L4 x4: RTX PRO 6000, cùng quy tắc, giới hạn chờ 40 phút.
Cài đặt: `research_v2/ops/krun.py` (đẩy/huỷ/đẩy lại/đổi acc, precheck), `research_v2/lib/multigpu.py` (1 tiến trình mỗi GPU,
hàng đợi LPT động), `research_v2/ops/gpu_caps.json` (acc → shape, đo bằng kernel `research_v2/ops/probe_gpu.py`).

## D-022 (2026-12-14, chủ dự án) — V3.0 pivot: mở D3b với định nghĩa null mới
D3 FAIL vì gate "any step" (2/104, Wilson upper .067). Hai sự kiện đó đều có ích. Chủ dự án đồng ý mở D3b: seed mới
hoàn toàn (base 76.000.000) và null mới = "consolidation gây hại" (thay cho "có bước được chứng nhận"). D3b PASS
(harmful 0/104). Chi tiết: `research_v3/jobs/D3b-ARD-EGC-INTEGRATION/REPORT.md`.

## D-023 (2026-12-14, chủ dự án) — bỏ D5, đóng V3
D5-ARD-SCALABILITY bị bỏ qua (D4 FAIL, D6 bị chặn). Không chạy thêm job V3 nào. Kết quả đã merge (PR #1, #2).

## D-024 (2026-12-14, chủ dự án) — V4: residual chứng nhận trên LightGBM
Chủ dự án chọn hướng 1 trong đề xuất sau V3 (`research_v3/GPU_TIMING_AND_NEXT_DIRECTION.md`) và yêu cầu mở rộng
thêm các idea F1–F6. Plan: `research_v4/PLAN_V4.md` (PR #3). Chạy W0/E0 (PR #4), rồi E1/E2 (PR #5), cả hai FAIL:
- E1: lệch loss (chứng nhận Huber, nhưng base và metric là MSE).
- E2: thiếu power.

## D-025 (2026-12-14, chủ dự án) — V5.1 CSRA + "E1b gộp F1"
Chủ dự án gửi gói `ECG_CSRA_Test_Execution_V5.1` (75 test, track E/P/S) và yêu cầu chạy đề xuất "E1b gộp F1 (loss
bình phương + cross-fit)" cùng toàn bộ test. Cách hiện thực:
- Spec §1.2 cấm chứng nhận bằng `ClippedSquaredLoss.from_targets()` (cận lấy từ quantile mẫu). Vì vậy chứng nhận
  bằng Huber với δ lấy từ y_S. δ ≈ 7 so với residual ≈ 1, nên Huber gần như bình phương. RMSE chỉ là metric phụ,
  không chứng nhận.
- F1 = FrozenBaseCRB với toàn bộ residual learner được cross-fit. Arm "cross-fit certification" chưa chạy.

Sửa đổi so với spec (ghi trong protocol trước full):
- P0-05: tie-break với dung sai 1e-9.
- P1: dung sai 1e-12 khi gán nhãn null.
- S1: amendment A1 (thêm thiết kế nhiễu thấp).
- P2: γ0 = 0, ε = .01.

Code chỉ nằm trong `research_v5/`. Không đổi `ecl/` hay defaults. Loop kq vẫn tắt. Kết quả và hướng tiếp:
`research_v5/HANDOFF_V5.md`.

## D-026 (2026-12-15, chủ dự án) — E3b: V cùng giai đoạn với T; chạy screening
Sau red flag ở E3 screening (bike, temporal: chứng nhận trên V nhưng hại T vì T nằm ngoài support của V), chủ dự án
yêu cầu viết giao thức E3 mới với V cùng giai đoạn T, rồi chạy screening.
- Thiết kế: giai đoạn triển khai (30% cuối) được chia thành khối (bike 24 h, wind 7 ngày), gán ngẫu nhiên vào V hoặc T.
  Task iid/grouped giữ nguyên như E3. Seed mới.
- Luật red flag đăng ký trước.
- Đây là sai lệch cố ý khỏi spec §4.4 ("latest T").
- Giao thức: `research_v5/results/E3b-REAL/protocol.md`, khoá ở commit `c4f9094`. Full chỉ chạy sau khi chủ dự án đồng ý.

## D-027 (2026-12-15, chủ dự án) — E3b amendment A1 + chạy full
Chủ dự án chọn "Sửa và chạy full".
- Amendment A1: ở size "full", S = toàn bộ S-pool, V = toàn bộ V-pool. Sửa lỗi làm tròn bỏ mất 3 task. Khoá lại ở
  commit `1c46246`, trước khi chạy full.
- Kết quả full: E3b-01 FAIL (3/8 task dương, không có lợi thế thực dụng so với retrain); an toàn 0/66.
- Theo spec, E4 bị chặn. Chi tiết: `research_v5/results/E3b-REAL/FULL_RESULT.md`.

## D-028 (2026-12-15) — Quy tắc giao tiếp/tự chủ mới + bắt đầu V6.0 SABER
Chủ dự án gửi gói `ECG_SABER_Research_Execution_V6.0` ("Chạy đi, nhớ áp dụng tất cả quy tắc tối ưu đã quy định").
Quy tắc mới (ghi vào CLAUDE.md + `research_v6/OPS_RULES_V6.md`):
- Hạn chế in ra màn hình; chỉ hiện tiến độ %; khi xong báo số test case tích cực/tiêu cực.
- Không dừng hỏi ý kiến; ý tưởng mới → `research_v6/NEXT_BATCH_IDEAS.md` cho lần chạy đồng loạt sau.
- Không cần cảnh báo token Kaggle/HF (vẫn không commit token). Chỉ hỏi khi lỗi môi trường / cần thêm acc Kaggle.
- Gói V6 nói "không commit/push khi chưa được phép"; chủ dự án đã cho phép tự chạy toàn bộ → commit/push lên nhánh
  làm việc như các lượt trước (merge vào main vẫn cần lệnh cho phép chính xác).

## D-029 (2026-12-15) — W2 gate FAIL (lỗi đa kiểm định của luật gate); vẫn chạy W3 dev; W4 bị chặn
- W2 full: 16 PASS, 3 REPORTED, 1 FAIL (S1-19: 2/2000 chứng nhận với G≡.001, luật "0 chứng nhận").
- Gate FAIL chỉ ở `mass_coverage_all`: 3/49 design vượt ngưỡng từng design. Miss gộp .0211 (CP trên .0218 < δ).
- Không đổi luật đã khoá. Lý do: W3 là phát triển, không phải xác nhận, nên vẫn chạy (ghi chú gate FAIL).
- W4 (xác nhận trên task mới) KHÔNG chạy vì gate W2 FAIL theo luật khoá → NOT_RUN.
- Đề xuất sửa luật gate: `research_v6/NEXT_BATCH_IDEAS.md` I-07.

## D-030 (2026-12-15) — Amendment W3-A1: dung sai làm tròn tương đối trong betting CS
- W3 screening: 9/50 unit lỗi "observed D violates [−B,B]" do round-off khi |y| lớn.
- Sửa `common/betting_cs.py`: tol = 1e-10 + 1e-9·max(1,B). Với mọi input trước đây không lỗi, đầu ra trùng bit-for-bit.
- Stress test: sai số thực tối đa 8.6e-14·B.
- Lock W0/W1/W2/W3 cấp lại; lock cũ lưu ở `LOCK_pre_W3A1.json`. Screening giữ nguyên (gate FAIL có 9 unit lỗi); chạy full sau sửa.

## D-031 (2026-12-16, chủ dự án: "Chạy V7") — bắt đầu V7 SABER-X + CMM theo `research_v6/RESEARCH_DIRECTIONS_V7.md`
- Cây mới `research_v7/` (không sửa code/lock V6; V6 dùng lại qua import). Seed master 71000000.
- Job: X0-AUDIT, X1-CORRECTNESS, X2-SYNTH (replay W2, so cặp V6 vs SABER-X), X3-DEV (replay W3, cùng split/F/plan),
  X4-CONFIRM (4 task OpenML CTR23 chưa đụng, sha256 khoá; chỉ chạy nếu GATE_X2 và GATE_X3 PASS).
- Mọi protocol + analysis khoá (LOCK.json) trước khi chạy full. X4 có công bố 1 unit smoke chạy trước khi khoá (kiểm tra
  pipeline); luật C1/C2 lấy nguyên từ RESEARCH_DIRECTIONS_V7.

## D-032 (2026-12-16) — Amendment X3-A1: sửa số unit kỳ vọng 80 → 100
- Lỗi số học trong protocol X3 (quên đếm 20 unit E3). Sửa trước khi phân tích bất kỳ dòng full nào; chỉ đổi con số.
- Lock cấp lại; lock cũ `research_v7/results/X3-DEV/LOCK_pre_A1.json`.

## D-033 (2026-12-16, chủ dự án) — hạ ngưỡng FAIL; hướng âm nhẹ phải thử biến thể
"Hạ ngưỡng đánh giá fail… Chỉ đánh fail khi 1 hướng thực sự cho ra kết quả quá tiêu cực… kiểm tra lại code thật kĩ nếu 1
hướng fail… hướng tiêu cực 1 chút thì thử nghiệm thêm / đổi 1 chút." → thang STRONG_POS/POS/MIXED/MILD_NEG/FAIL trong
`research_v7/OPS_RULES_V7.md`. Áp dụng ngay: X5-VARIANTS (biến thể cho cv, PrPl-EB, probe, power IID của CMM) + phân loại
lại kết quả V6/V7 (`research_v7/RECLASSIFICATION_V7.md`).

## D-034 (2026-12-16) — X5 kết quả + mở X6-FRESH (xác nhận mới cho biến thể clip)
X5-VARIANTS (khám phá, khoá eedd14f): clip chặt / menu clip STRONG_POS (vùng A triển khai 46 → 84–89 /120, hại 0–1);
fh_eb, cv, fixseq, split MILD_NEG; probe 300/1000 MIXED; coverage PASS; sanity base == X3 PASS. Vì lưới clip được chọn
sau smoke X4 và task X4 dùng lần 2 → khoá X6-FRESH (4 task CTR23 chưa đụng: kin8nm, pumadyn32nh, naval, sarcos; bỏ cột
đích phụ đăng ký trước) TRƯỚC khi chạy unit nào. Kết quả: `research_v7/results/X6-FRESH/REPORT.md`.

## D-035 (2026-12-16/17) — VECTOR V7.0 chạy W0–W3; W4 dừng; lưu toàn bộ lên nhánh V8
Gói ECG_VECTOR_Research_Execution_V7.0 chạy dưới `research_v7/vector/` (khoá giao thức trước mỗi full). W0 6/6, W1 28/28,
W2 GATE PASS (20 PASS, V2-06 NEG, 2 REPORT_ONLY), W3 GATE FAIL (R3-03, R3-05 NEG). Sau screening W3 (MILD_NEG) đăng ký
4 biến thể W3b (addendum, khoá lại TRƯỚC khi đọc full; gate giữ nguyên). Hình học chính coord chọn bằng dev probe trước
khoá. Sửa vận hành sau full (optimizer O(m²) → O(mK), runner chống OOM) → khoá lại tất cả với relock_note (quyết định
giống hệt). Chẩn đoán hậu kiểm W3 (không đăng ký): số hạng population chặn mọi triển khai trên temporal. W4 cần ≥ 12
family mới (chỉ có 2: 44974, 44975) → chờ chủ dự án. Chủ dự án yêu cầu (2026-12-17) lưu toàn bộ kết quả lên nhánh `V8`.

## D-036 (2026-12-17) — VECTOR W5 (đợt ý tưởng tiếp, chủ dự án: "Chạy đợt ý tưởng tiếp"; ý tưởng mới lên nhánh V8)
W5 đăng ký + khoá trước full (dev, dùng lần 2 task W3): T5-EB (primary), φ bin của F, union, chẩn đoán. Kết quả: VALID
PASS, UTILITY FAIL; population NEG (m_needed ≈ 1e5), batch bins STRONG_POS trên bike (một dataset). Smoke phát hiện cvxpy
warm start → sửa warm_start=False, khoá lại W0–W3 (relock_note), chạy lại W3 full: 0 quyết định đổi. Amendment W5-A1
(tái lập, trước screening). Mọi kết quả và ý tưởng mới lưu trên nhánh `V8` (và nhánh làm việc).

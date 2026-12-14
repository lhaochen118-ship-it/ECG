# ECG / EGC — CSRA Test Execution Specification V5.1

**Mục đích:** chuyển Research Pivot V5.0 thành danh sách test có thể code và chạy trực tiếp.  
**Repository:** https://github.com/lhaochen118-ship-it/ECG  
**Baseline audit:** `main` tại `0371a26aacfc3e07dcc798f6905126359b767fcf` (V5.0 audit).  
**Trạng thái:** test protocol / implementation guide; chưa chạy các test V5.1, chưa sửa repository.

## 0. Quyết định kỹ thuật bắt buộc trước khi chạy

V5.1 làm rõ 5 điểm để tránh chạy sai ý tưởng:

1. **Base model thật sự frozen:** train `F` chỉ trên historical `H`; serialize + hash; từ lúc bắt đầu S/V đến khi kết thúc không gọi `fit`, `partial_fit` hoặc `refit` trên F.
2. **Cross-fit toàn bộ residual learner:** fold k chỉ được dùng `S \ I_k` để fit mọi block/path tạo prediction cho `I_k`. OOF prediction của base model đơn thuần không đủ.
3. **Custom prediction wrapper:** `ecl.core.ECL.decision_function()` hiện khởi tạo prediction bằng `self.f0_`, không phải prediction của frozen base. Không dùng nguyên `ECL.predict()` cho CRB. Adapter V5 phải khởi tạo bằng `F(x)` và cộng đúng residual segment đã được chứng nhận.
4. **Track P sampling:** global risk stream phải là random sample độc lập từ population; mỗi subgroup có stream riêng được lấy ngẫu nhiên conditional on group. Không được gộp các nhãn oversample theo nhóm rồi lấy mean không trọng số làm global risk.
5. **Track S ratio set:** dùng `U_S`, `U_T` unlabeled độc lập với labelled certification set V; partition bins được khóa trước; nếu source-bin lower confidence bound bằng 0 thì `W_max` không hữu hạn và phải ABSTAIN.

Các điểm 3–5 là sửa kỹ thuật quan trọng so với mô tả ngắn V5.0.

## 1. Cấu trúc dữ liệu và estimand

### 1.1 Track E — bốn tập dữ liệu

- `H`: historical labelled data; chỉ dùng train base model F.
- `S`: update labelled data; chỉ dùng đề xuất residual blocks, chọn family/path, fit patch, xác định clipping và Huber delta.
- `V`: labelled certification data; chỉ dùng e-process / checkpoint certification. Không được dùng `y_V` để fit F, fit block, chọn family, chọn features, chọn path hoặc thay đổi clipping.
- `T`: sealed labelled test; chỉ mở sau khi toàn bộ predictor và certificate đã cố định.

Các tập phải disjoint theo unit/subject/time group. Nếu dữ liệu có subject/session/customer lặp lại, split theo group ID; không split row ngẫu nhiên.

### 1.2 Loss và dấu của improvement

Dùng quy ước thống nhất:

`D_i = loss(y_i, F(x_i)) - loss(y_i, F_patch(x_i))`.

`D_i > 0` nghĩa là patch cải thiện.

Với Huber loss threshold `delta_H`, chuẩn Huber hiện tại trong `ecl/losses.py` có Lipschitz constant theo prediction bằng `L=delta_H`. Nếu prediction displacement bị chặn `|F_patch(x)-F(x)| <= M`, thì:

`D_i >= -delta_H * M`.

Đặt `B_E = delta_H * M`. Với margin `gamma >= 0`:

`Z_i = (D_i - gamma) / (B_E + gamma) >= -1`.

Không được lấy `Huber certificate` để kết luận RMSE không tăng. RMSE chỉ là secondary metric trên T.

**Không dùng `ClippedSquaredLoss.from_targets()` làm chứng nhận squared risk:** class hiện tại lấy clipping bounds từ sample quantiles; điều đó không phải domain bound được biết trước. Nếu cần squared-risk certificate, phải có target bounds cố định theo domain trước khi xem dữ liệu hoặc theorem moment riêng.

### 1.3 Track P — estimand

Một patch duy nhất được chọn từ S; groups `G_1,...,G_K` và margins được pre-register trước khi xem `y_V`.

- Global: `Delta_0 = E[D]`, cần `Delta_0 > gamma_0`.
- Group g: `Delta_g = E[D | G=g]`, cần `Delta_g > -epsilon_g`.

Null components:

- `H0_0: Delta_0 <= gamma_0`.
- `H0_g: Delta_g <= -epsilon_g`.

Accept patch khi **tất cả** e-processes vượt `1/alpha`. Đây là intersection-union test. Không Bonferroni qua groups cho quyết định all-must-pass này; nhưng nếu test nhiều patch candidates trên V thì phải có multiplicity control cho patch candidates.

Với `D >= -B_P`, group margin `m_g=-epsilon_g` dùng:

`Z_g = (D - m_g)/(B_P + m_g) = (D + epsilon_g)/(B_P - epsilon_g)`.

Điều kiện bắt buộc: `B_P > epsilon_g`. Nếu không, không chạy test đó.

### 1.4 Track S — estimand và assumption

- Source labelled validation: `(X_i,Y_i) ~ P_S`.
- Target unlabelled covariates: `U_T ~ P_T^X`.
- Source unlabelled covariates: `U_S ~ P_S^X`.
- Covariate shift assumption: `P_T(Y|X)=P_S(Y|X)`.
- Density ratio: `w*(x)=dP_T^X/dP_S^X`.
- Bins cố định `B_1,...,B_J`; phiên bản V5.1 chỉ chứng nhận khi `w*(x)=w_j*` constant trong mỗi bin.

Build confidence set W từ U_S/U_T, độc lập với labelled V. Với `D_i=loss(F)-loss(F_patch)` và `D_i >= -B_S`:

`D_lower_i = inf_{w in W} w(X_i) D_i`.

Nếu `w* in W`, pointwise `D_lower_i <= w*(X_i)D_i`; do đó `E_S[D_lower] <= E_T[D]`.

Với `0 <= w <= W_max`, `D_lower >= -W_max*B_S`. Đặt:

`Z_i = (D_lower_i - gamma)/(W_max*B_S + gamma) >= -1`.

Tổng false-certificate bound là `alpha + delta_ratio`, với điều kiện coverage `P(w* in W)>=1-delta_ratio`.

**Phạm vi:** không claim theorem cho arbitrary concept shift, density ratio thay đổi bên trong bin, time dependence hoặc support violation.

## 2. Quy mô chạy theo ba tầng

| Level | Mục đích | Quy mô khuyến nghị | Quyết định |
|---|---|---|---|
| Smoke | Phát hiện lỗi logic, shape, leakage, numerical issue | 1–100 rep / 1–2 tasks / n nhỏ | Không dùng để kết luận khoa học |
| Screening | Ước lượng runtime, power, calibration thô, chọn config hợp lý | 300–1,000 rep; 3–4 tasks | Chỉ được scale nếu không có red flag |
| Full / confirmation | Calibration và đánh giá đã pre-register | 2,000–5,000 rep; nhiều task độc lập | Dùng cho gate đã khóa |

Không scale nếu smoke fail. Không sửa code sau khi mở kết quả full rồi gọi run sau là confirmation. Mọi thay đổi sau full run phải có version mới và protocol mới.

### 2.1 Seed và độc lập

Dùng seed tách biệt theo `(track, test_id, replicate_id, split_id)`, không dùng global RNG chung.

```python
import hashlib
import numpy as np

def make_rng(master_seed, track, test_id, replicate_id):
    token = f"{master_seed}|{track}|{test_id}|{replicate_id}".encode()
    seed = int.from_bytes(hashlib.sha256(token).digest()[:8], "little")
    return np.random.default_rng(seed)
```

Mỗi Monte Carlo replicate phải sinh dataset mới: H/S/V/T hoặc source/target U/V mới. Không được gọi 5,000 random split trên cùng một dataset cố định rồi coi là 5,000 independent replications.

### 2.2 Confidence intervals

- False certificate / false safe acceptance: one-sided exact Clopper–Pearson 95% upper bound.
- Ratio-set coverage: one-sided exact Clopper–Pearson 95% lower bound.
- Real-data utility: task-level paired effect; bootstrap/resample ở **task/domain level**, không coi 10 seeds trên một task là 10 tasks độc lập.
- Report cả raw numerator/denominator; không chỉ report tỷ lệ.

Với `k` events trên `n` independent replications, one-sided upper bound:

`U = BetaQuantile(0.95; k+1, n-k)` (với k<n; nếu k=n thì U=1).

Với `k` covered sets, one-sided lower bound:

`L = BetaQuantile(0.05; k, n-k+1)` (với k>0; nếu k=0 thì L=0).

## 3. W0 — Common audit and harness tests

| ID | Test | Smoke | Screening / Full | PASS condition |
|---|---|---|---|---|
| C0-01 | Repo guard | Verify branch/HEAD and project locks | Recheck before each wave | `ops/kq.py` remains OFF; no production edits |
| C0-02 | Protocol lock | One toy job | Every job | Protocol + config + code hash recorded before raw result inspection |
| C0-03 | Split isolation | 100 rows with synthetic IDs | Every real task | H/S/V/T disjoint by row and group IDs; no subject leakage |
| C0-04 | Reproducibility | Run same 3 units twice | 100 units | Same seed gives same data hash, candidate path and prediction within deterministic tolerance |

Additional harness assertions:
- `np.isfinite` on all predictions, losses, Z values and e-process wealth.
- Do not silently drop timeout, OOM, NaN, empty-group or failed-fit units.
- Every failure writes a JSONL row with `status="failed"` and `failure_reason`.
- BLAS/OpenMP thread counts fixed to 1 inside process workers unless a measured reason says otherwise.
- Never kill or inspect non-ECG Kaggle kernels. Do not restart `ops/kq.py`.

## 4. Track E — Frozen-base CRB

### 4.1 E0 correctness suite

Run these before any calibration simulation.

| ID | Exact case | Smoke | Full unit test | Expected |
|---|---|---|---|---|
| E0-01 | Frozen base | Fit F on H; hash model before/after S/V | 20 seeds | Model hash and predictions unchanged |
| E0-02 | Split isolation | 1 synthetic split | 100 split seeds | No overlap; group/time units remain intact |
| E0-03 | Zero patch | Empty path / no checkpoint passes | 10 seeds | `predict(X)` bit-identical to `F.predict(X)` |
| E0-04 | V-label mutation | Fit twice; permute `y_V` only | 50 seeds | F, S proposals, family, path, eta, H, M unchanged; certificate/selected certified checkpoint may change |
| E0-05 | Full learner cross-fit | 3-fold, one candidate | 20 seeds | Each OOF row predicted by block/path that never fitted on that row |
| E0-06 | Fold leakage sentinel | Poison held-out fold labels | 20 seeds | Poisoning `y[I_k]` cannot change fold-k fitted blocks or prediction on I_k |
| E0-07 | Predictor/certificate equality | Reconstruct F + clipped residual path | 100 X points | Validation predictions and deployment predictions exactly match |
| E0-08 | Huber lower bound | Extreme y, residual, boundary moves | 10,000 random pairs | `D >= -delta_H*M - tol` |
| E0-09 | Z contract | `D=-B`, `D=gamma`, large positive D | all margins | `Z >= -1`; denominator positive |
| E0-10 | E-process contract | Compare class vs direct product | 100 vectors | Log wealth matches direct computation |
| E0-11 | Checkpoint multiplicity | 1, 2, 4, 8 checkpoints | 500 simulated paths | Per-checkpoint alpha = alpha/T; any-step error calibrated |
| E0-12 | No-cert fallback | All candidates have negative/zero signal | 100 seeds | Returns original F, no residual step |
| E0-13 | Adversarial inputs | Constant features, duplicates, NaNs, extreme scales | 20 seeds each | Either finite deterministic result or explicit fail-closed status |
| E0-14 | No refit claim | Attempt `refit(S+V)` in test harness | 1 integration test | Refit output has `certified=False`; never reused as certified predictor |

**Important implementation detail:** current `ECL.decision_function()` starts from `self.f0_`, not from an external frozen base. V5 must implement its own `FrozenBaseCRB.decision_function()` that starts with `base_model.predict(X)` and adds the exact certified segment. Do not simply instantiate `ECL.fit()` and replace the intercept.

#### E0 pseudocode

```text
INPUT: frozen base F; labelled S; labelled V; fixed candidate families
ASSERT hash(F) is frozen

base_S = F.predict(X_S)
base_V = F.predict(X_V)
loss = Huber(delta estimated from y_S only)

split S into K outer folds I_1,...,I_K
FOR each family:
    initialise each fold k:
        train_prediction[k] = F(X[S \\ I_k])
        heldout_prediction[k] = F(X[I_k])

    path = []
    FOR t = 1,...,T_max:
        FOR each candidate block c:
            fit c only on S \\ I_k residuals for each fold k
            predict candidate correction on I_k
            combine held-out predictions across folds
            compute S-only cross-fitted improvement
        choose best candidate using S only
        advance each fold-specific residual model
        fit selected block on all S and save its deployment block
        save cumulative S and V correction

    select family/path using cross-fitted S risk only

FOR each predeclared checkpoint t:
    M_t = S-only bound used by the deployed clipping rule
    F_t(V) = F(V) + clip(G_t(V), -M_t, M_t)
    D_t = Huber(y_V,F(V)) - Huber(y_V,F_t(V))
    Z_t = (D_t - gamma)/(delta_H*M_t + gamma)
    run MixtureBettingEProcess at alpha / number_of_checkpoints

choose lowest V Huber loss among simultaneously certified checkpoints
if none certified: choose F
DEPLOY exactly F + the certified clipped residual segment
```

### 4.2 E1 — Null calibration

Separate the *betting engine* from the *end-to-end proposal pipeline*.

| ID | Null distribution | Smoke | Screening | Full |
|---|---|---:|---:|---:|
| E1-01 | Rademacher boundary: Z∈{-1,+1}, mean 0 | 100 | 1,000 | 5,000 |
| E1-02 | Skewed two-point mean-zero boundary | 100 | 1,000 | 5,000 |
| E1-03 | Gaussian / low-variance symmetric | 100 | 1,000 | 5,000 |
| E1-04 | Heavy upper tail, lower bounded at -1 | 100 | 1,000 | 5,000 |
| E1-05 | Heteroscedastic symmetric noise | 100 | 1,000 | 5,000 |
| E1-06 | Permutation null: Y independent of X | 20 end-to-end | 100 | 500–1,000 end-to-end |
| E1-07 | Oracle-base null: F=f0 exactly; Y=f0(X)+epsilon | 20 end-to-end | 100 | 500–1,000 end-to-end |
| E1-08 | Optional stopping: check every prefix n | 100 | 1,000 | 5,000 |
| E1-09 | Multiple checkpoints + S-only path selection | 100 | 1,000 | 5,000 |
| E1-10 | Positive drift control, E[Z]>0 | 100 | 1,000 | 5,000 |

For E1-01..05 and E1-08..10, simulate the E-process directly; these are cheap and should reach 5,000 independent replicates per distribution. For E1-06/07, run the actual CRB proposal/certification pipeline at smoke 20, screening 100, and full 500–1,000 per null. The formal finite-sample validity comes from the theorem and the correct data split; end-to-end simulation is a bug detector, not a substitute for proof.

**Null generators:**
- Permutation null: draw X and Y independently; do not permute after fitting F.
- Oracle-base null: set F=f0; generate Y=f0(X)+epsilon with conditional median/mean zero as required by the loss estimand.
- Noise: Gaussian, symmetric Student-t (finite and infinite variance variants), heteroscedastic symmetric, two-point boundary.
- For Huber, heavy tails are allowed because the *loss difference* is bounded by the prediction displacement, not because Y itself is bounded.

**E1 gate:**
- alpha=.05; checkpoint levels sum to <=.05.
- Report any-checkpoint false certificate, harmful accepted update, and per-checkpoint crossing separately.
- Direct-process one-sided 95% upper false-certificate bound <=.06.
- End-to-end null pipeline: no unexplained inflation; any observed failure triggers audit of split, Z bound, and multiplicity before proceeding.
- Under positive drift, report power and median stopping sample; do not optimize thresholds on the full test.

### 4.3 E2 — Positive controls and negative controls

Historical regime H has `Y=f0(X)+noise`; after deployment, update regime has `Y=f0(X)+g*(X)+noise`. Train F only on H. Fit patch on S, certify on V, evaluate on T.

| ID | Residual structure g*(x) | Candidate expected to recover | Smoke | Full reps / n_update |
|---|---|---|---:|---:|
| E2-01 | Constant shift `c` | CONST | 50 | 100 / {500, 2k, 5k} |
| E2-02 | Linear `a*x_j` | LIN | 50 | 100 / {500, 2k, 5k} |
| E2-03 | Smooth `a*sin(2πx_j)` | SHAPE | 50 | 100 / {500, 2k, 5k} |
| E2-04 | Pair interaction `a*x_j*x_k` or smooth pair | PAIR | 50 | 100 / {500, 2k, 5k} |
| E2-05 | Binary group offset, group feature predeclared | SHAPE on binary group feature / explicit GROUP block | 50 | 100 / {500, 2k, 5k} |
| E2-06 | High-order 3-way interaction outside candidate family | None expected reliably | 50 | 100 / {500, 2k, 5k} |
| E2-07 | No residual: g*=0 | None | 50 | 100 / {500, 2k, 5k} |
| E2-08 | Support extrapolation: target x outside H support | LIN/SHAPE only if extrapolation is learnable | 50 | 100 / {500, 2k, 5k} |
| E2-09 | Low SNR / small update n | May abstain | 50 | 100 / {200, 500, 1k} |

For `n_update`, define `n_S=60%`, `n_V=40%`; T is a separate fresh sample. Use oracle F in the smoke test to isolate patch mechanics, then LightGBM trained on H for screening/full. Use a fixed signal-to-noise design, not a dense grid. Include at least one moderate and one weak signal level.

Metrics:
- Huber risk gain on T: `mean(loss(F)-loss(F_patch))`; positive is good.
- Certification rate, harmful certificate rate, abstention rate.
- Correct structure recovery rate (only for structures with an identifiable expected block).
- Number of proposed/accepted steps, V labels used, runtime, peak memory.
- RMSE on T as secondary, explicitly not certified.

**E2 gate at n_update=2,000:** at least 3 of 4 core structures (E2-01..04) show positive median certified Huber gain; median gain >=5% relative to frozen F across those passing structures. E2-05 is a separate group-structure extension. E2-06/07 must not produce a high harmful-certificate rate. E2-08 is reported as extrapolation stress, not general OOD guarantee.

### 4.4 E3 — Real development screen

Use eight development tasks already identified in V3/V4 development material (not confirmation tasks):
`moneyball`, `bike_sharing_dc`, `diamonds`, `wind_ireland`, `house_prices_ames`, `employee_salaries`, `qsar_tid_11`, `california_housing`.

Before running, revalidate each task's license, data hash, target type, duplicate/group structure and current row count. If a task has natural time/domain order, preserve it; otherwise label it as i.i.d. random-split evaluation, not drift evaluation.

Default split for a sufficiently large i.i.d. task:
- H 50%, S 20%, V 15%, T 15%.
- If task is time ordered: earlier H, then S, then V, then latest T; never random-shuffle across time.
- If groups/subjects repeat: split by group and adjust ratios to preserve group separation.

Arms:
1. `F_frozen` — base LightGBM trained on H.
2. `CRB_uncert` — same S-only patch path, all selected steps applied without certification (lesion only).
3. `CRB_cert` — proposed method; V certifies, T scores.
4. `LGB_retrain_HS` — retrain on H∪S (same update labels available to CRB).
5. `LGB_retrain_HSV` — upper-reference using V labels; not equal label budget and not the main fair comparator.
6. `LGB_tuned_HS` — pre-registered tuning budget using H∪S.
7. `ScoreStop` — if a valid implementation exists.
8. `LTT/aLTT` — if implementation and estimand match.
9. `RP test` — diagnostic, not an update certificate.

Sizes: update n={500, 2,000, 5,000, full available}; 5 seeds per task/size in screening. No Optuna sweep outside the registered budget.

E3 gate:
- Median Huber gain vs F_frozen >0.
- At least 6/8 tasks have positive median Huber gain.
- No task median Huber risk degradation >5%.
- CRB must be compared with LGB_retrain_HS and LGB_tuned_HS at matched labels/compute. If retraining dominates at similar cost, report no practical advantage.
- Report time-to-update, total fit time, V label cost, and abstention.

### 4.5 E4 — Fresh confirmation

- Minimum 8 untouched tasks; target 12–20 if metadata/licensing allow.
- 10 pre-registered splits per task where dataset size permits; seeds are nested within task.
- No task used in E0/E1/E2/E3 for threshold, family or code selection.
- Freeze code SHA, base-model config/hash, H/S/V/T split hashes, family list, path limit, alpha, gamma, Huber delta rule, clipping quantile, and all gates.
- Primary endpoint: task-level mean Huber gain vs frozen F.
- Inference: average seeds within each task, then perform task-cluster bootstrap / paired task-level analysis. Do not treat seeds as independent tasks.
- Gate: task-level 95% CI for mean Huber gain >0; >=70% tasks positive; no task median degradation >5%.
- If only 8 tasks exist, label evidence limited; do not overstate external validity.

## 5. Track P — Pareto-safe groupwise adaptation

### 5.1 P0 — Theory and implementation contracts

| ID | Test | Smoke | Full | PASS |
|---|---|---:|---:|---|
| P0-01 | IUT logic: all components must cross | Exhaust 2–4 group Boolean patterns | Property test 10k random patterns | Accept iff global and every group certified |
| P0-02 | Margin transform with negative margin | Test D=-B, margin=-epsilon | 10k random D | `B>epsilon` and Z>=-1 |
| P0-03 | Independent global stream | Small synthetic streams | 1k simulations | Global estimator sees iid population stream, not adaptively oversampled groups |
| P0-04 | Group-conditional streams | K=2, 20 rows/group | 1k simulations | Each group's next sample is fresh iid conditional on that group |
| P0-05 | Predictable allocation | Log every choice and history hash | 10k allocation decisions | Choice uses only past observations; no future stream peek |

### 5.2 P1 — Synthetic scenarios

Use bounded paired improvement D in `[-B_P, B_P]` (or prove a lower bound if upper is unbounded). Recommended smoke `B_P=1`, `alpha=.05`, `gamma_0=.05`, `epsilon_g=.02`; pre-register these before the full run.

Generate group means `mu_g` using a two-point distribution `D=+1` with probability `(mu_g+1)/2`, else `D=-1`; this gives exact mean `mu_g` and respects the lower bound. Add a separate heteroscedastic bounded distribution stress.

| ID | Scenario | What it tests | Smoke | Full |
|---|---|---|---:|---:|
| P1-01 | All groups safely improve | Power under clean alternative | 100 | 2,000 |
| P1-02 | Global improves, one group violates margin | IUT blocks unsafe patch | 100 | 2,000 |
| P1-03 | Rare group harmed (prevalence .5%, 2%) | Rare subgroup safety / abstention | 100 | 2,000 |
| P1-04 | Global no-improvement | Global null type-I | 100 | 2,000 |
| P1-05 | Global neutral, all groups non-inferior | Global condition still blocks acceptance | 100 | 2,000 |
| P1-06 | One group exactly at `-epsilon_g` | Boundary type-I calibration | 100 | 2,000 |
| P1-07 | Heterogeneous group variance | Robustness to unequal variance | 100 | 2,000 |
| P1-08 | Adaptive bottleneck vs uniform allocation | Labels saved at matched power | 100 | 2,000 |
| P1-09 | Minimum pilot / group starvation | Every group gets predeclared pilot | 100 | 2,000 |
| P1-10 | Overlapping groups | Stress only; not main theorem unless sampling proof covers it | 100 | 500 |

Core design:
- K={2,5,10}.
- Prevalence: balanced; one group 10%; rare group 2%; extreme rare .5%.
- Scenarios: all-safe, one-harm, rare-harm, global-null, global-neutral, boundary.
- Smoke: 100 reps per selected config (K=2/5/10; balanced + rare; all-safe/one-harm/rare-harm).
- Screening: 500 reps per config.
- Full: 2,000 independent reps per registered design; vectorize simulation where possible.

### 5.3 Adaptive label allocation algorithm to implement

Use two independent data channels:
- `global_stream`: fresh iid sample from the population, used only for global e-process.
- `group_stream[g]`: fresh iid sample conditional on group g, used only for group-g e-process.

Pre-register:
- pilot `m0=20` labels per group;
- fixed total group-label budget `B_group`;
- per-group maximum;
- policy = `uniform` or `adaptive_bottleneck`;
- e-process grid = existing `DEFAULT_GRID`.

Adaptive policy:
1. Give every group exactly m0 pilot observations.
2. Update each group e-process.
3. Estimate past log-growth `g_hat_g` using only its already observed Z values and the fixed lambda grid.
4. If any group has no positive estimated growth after the pilot, fail closed or continue only under a separately pre-registered no-futility variant.
5. For each active group, estimate remaining sample requirement:
   `need_g = max(0, log(1/alpha)-logE_g) / max(g_hat_g, g_floor)`.
6. Request next label from the active group with largest `need_g`; update its e-process.
7. Stop when all group e-processes cross, a group hits its cap, or total budget is exhausted.
8. Accept only if global and every group e-process cross.

This is predictable because each allocation decision uses only past observations. The validity proof still requires the next observation from the selected group's stream to be fresh iid conditional on that group. The allocation rule affects efficiency, not the e-process threshold.

**Important:** if labels are collected by random population sampling and rare-group membership is unknown before labeling, count rejection/screening cost (approximately proportional to `1/prevalence`) in label cost. Do not report only accepted subgroup labels.

P1 gate:
- Across all composite-null scenarios, one-sided 95% upper false-safe-acceptance bound <= alpha+0.01.
- Under moderate all-safe alternative, power >=80% at the registered maximum label budget.
- Adaptive policy saves >=20% median total label cost vs uniform at matched false-safe rate and loses <=5 percentage points of power.
- If adaptive is not better, retain uniform allocation and do not claim adaptive novelty.

### 5.4 P2/P3 real data

P2: 4–6 development tasks with groups defined by domain metadata (region, product class, customer segment, device family, etc.). Groups must be defined before V labels. Report global risk, each group risk, group counts, abstention rate, labels and sampling cost.

P3: 6 untouched grouped task/domain pairs. Lock group definitions, margins, patch path, alpha, budgets and data hashes before opening labels.

For sparse groups, report `ABSTAIN_INSUFFICIENT_EVIDENCE`; never mark the patch safe merely because the group had too few examples to detect harm.

## 6. Track S — Shift-robust density-ratio certification

### 6.1 S0 — Confidence-set implementation

Use fixed bins and separate unlabeled samples:
- `U_S`: source covariates only.
- `U_T`: target covariates only.
- `V`: source labelled certification pairs; independent of U_S/U_T.
- `T_T`: target labelled sealed test, opened only after certification.

For each bin j:
- `p_j = P_S(X in B_j)`, estimated from U_S.
- `q_j = P_T(X in B_j)`, estimated from U_T.
- `w_j*=q_j/p_j`, under piecewise-constant ratio assumption.

Construct two-sided Clopper–Pearson intervals for each of 2J bin probabilities. Set tail probability `tail=delta_ratio/(4J)` per one-sided tail. By Bonferroni, all p_j and q_j intervals cover simultaneously with probability at least `1-delta_ratio`.

`p_j in [pL_j,pU_j]`, `q_j in [qL_j,qU_j]`.

Then:
- `wL_j=qL_j/pU_j`.
- `wU_j=qU_j/pL_j`.
- If any `pL_j<=0`, set status `ABSTAIN_UNBOUNDED_RATIO`; do not clip or replace denominator with epsilon.
- `W_max=max_j wU_j`.

For observed source V row i in bin j:
- if `D_i>=0`, `D_lower_i=wL_j*D_i`;
- if `D_i<0`, `D_lower_i=wU_j*D_i`.

This is exactly `inf_{w_j in [wL_j,wU_j]} w_j D_i` for a rectangular confidence set.

### 6.2 S0 test matrix

| ID | Test | Smoke | Full | PASS |
|---|---|---:|---:|---|
| S0-01 | CP interval boundary k=0, k=n, middle k | 3 bins | property test 10k | Correct [0,1] edge handling and monotonic intervals |
| S0-02 | Simultaneous ratio coverage | 100 reps | 5,000 | Coverage lower 95% CI >= 1-delta-0.01 |
| S0-03 | Pointwise lower envelope | 100 X/D values | 100k values | If w* in W, D_lower <= w*D for every row |
| S0-04 | Robust Z lower bound | D=-B, w=Wmax | 100k values | Z>=-1 |
| S0-05 | U/V independence | mutate y_V | 100 seeds | W bounds and W hash unchanged |
| S0-06 | Support violation | q>0 where p=0 | 20 seeds | `ABSTAIN_UNBOUNDED_RATIO` |
| S0-07 | Alpha-delta accounting | alpha+delta boundary | property test | Config rejects alpha+delta > target error budget |

### 6.3 S1 — Synthetic shift tests

Use J={2,4,8} fixed bins. Smoke begins with J=2; only scale J=4/8 after finite W_max and coverage pass.

| ID | Shift / condition | Smoke | Screening | Full |
|---|---|---:|---:|---:|
| S1-01 | No shift, w*=1 | 100 | 500 | 5,000 |
| S1-02 | Moderate exact piecewise shift, Wmax≈2 | 100 | 500 | 5,000 |
| S1-03 | Strong but bounded shift, Wmax≈5 | 100 | 500 | 5,000 |
| S1-04 | Near support boundary, Wmax≈10 | 100 | 500 | 5,000 |
| S1-05 | Target-risk alternative above gamma | 100 | 500 | 5,000 |
| S1-06 | Target-risk null at/below gamma | 100 | 500 | 5,000 |
| S1-07 | Compare unweighted / plug-in / oracle / robust | 100 | 500 | 5,000 |
| S1-08 | Within-bin varying ratio | 100 | 500 | 1,000 stress |
| S1-09 | Concept shift: conditional changes | 100 | 500 | 1,000 stress |
| S1-10 | Empty/rare source bins | 100 | 500 | 1,000 stress |

Unlabelled sample sizes:
- Smoke: `n_U_S=n_U_T=500`, `n_V=500`, J=2.
- Screening: `n_U_S=n_U_T=2,000`, `n_V=1,000`, J=2/4.
- Full: `n_U_S=n_U_T=10,000`, `n_V=5,000`, J=2/4/8; use 5,000 independent replications for the registered core designs.

Use alpha=.025 and delta_ratio=.025 for total target error .05 unless another budget is pre-registered. Do not alter alpha/delta after seeing results.

**Comparators:**
1. Unweighted source e-process — not target-risk valid under shift; diagnostic only.
2. Plug-in importance weighting `q_hat/p_hat` — heuristic unless a valid ratio uncertainty theorem is supplied.
3. Oracle-weighted process using true w* — theoretical upper reference.
4. Weighted LTT — include if implementation exactly matches estimand and assumptions.
5. Robust uncertainty-set process — proposed method.

**Out-of-scope stress tests:** within-bin ratio variation and concept shift are not covered by the piecewise-constant covariate-shift theorem. Their job is to measure failure boundaries, not to pass the main theorem. If the method certifies under these violations, record that as a limitation and do not claim robustness beyond assumptions.

S1 gate:
- Simultaneous W coverage lower 95% CI >= 1-delta_ratio-0.01.
- Under covered exact piecewise-constant nulls, one-sided 95% upper false-certificate <= alpha+delta_ratio+0.01.
- Robust method has nontrivial power under at least two registered shifts and is not completely dominated by oracle/plug-in baselines at equal error and label budget.
- Any bin with pL=0, non-finite W_max or support failure must abstain.

### 6.4 S2/S3 real domain shift

S2: 4 source/target domain pairs. Use only source labels plus unlabeled target covariates for construction/certification. Target labels remain sealed. Before running, assess covariate-shift plausibility using metadata and unlabeled diagnostics only; do not use target labels to choose the pair or tune the method.

S3: 6 untouched source/target pairs. Freeze source/target domains, bins, U sample sizes, alpha, delta, ratio set construction, W_max policy, patch path and all hashes. Open target labels only once for final risk evaluation.

For real pairs, report:
- whether bins were predeclared or designed on a separate unlabeled design split;
- source/target bin counts and pL/pU/qL/qU;
- W_max and abstention;
- source certificate result;
- target test Huber gain;
- whether covariate-shift assumption is scientifically plausible or only assumed.

## 7. Shared baselines, metrics and reporting

### 7.1 Required metrics

**All tracks**
- certification / safe-acceptance rate;
- false-certificate rate and one-sided exact 95% CI;
- power under registered alternatives;
- abstention rate and reason;
- labels used / labels screened / total label cost;
- runtime, peak RAM, model size;
- raw per-replication output.

**Track E**
- Huber risk gain on T (primary);
- RMSE/MAE on T (secondary);
- CRB_cert vs CRB_uncert vs F_frozen;
- CRB vs retrain(H+S) at matched labels.

**Track P**
- global gain and every group gain;
- worst-group gain;
- minimum group sample size;
- false-safe acceptance;
- labels saved vs uniform.

**Track S**
- ratio-set coverage;
- W_max distribution;
- robust lower-gain width;
- target-risk false-certificate and power;
- target test gain.

### 7.2 Per-unit JSONL schema

Each unit must append one row:

```json
{
  "job_id": "S1-SHIFT-SIM",
  "test_id": "S1-02",
  "replicate_id": 17,
  "seed": 123,
  "protocol_hash": "...",
  "code_sha": "...",
  "data_hash": "...",
  "status": "ok",
  "n_H": 0,
  "n_S": 1200,
  "n_V": 800,
  "n_T": 10000,
  "alpha": 0.025,
  "delta_ratio": 0.025,
  "certified": false,
  "abstain_reason": null,
  "target_huber_gain": null,
  "runtime_s": 1.2,
  "peak_memory_mb": 120.0
}
```

Use `null` when a metric is undefined. Do not omit failed units.

### 7.3 Analysis rules

- Write the analysis script before opening full raw results.
- Freeze task lists, splits, thresholds and primary endpoints.
- Do not report a pooled row-level CI across tasks as if all rows were independent.
- For multiple checkpoints use the registered alpha allocation.
- For P IUT, no Bonferroni across groups; but do not generalize this to multiple patch candidates.
- For S, total error budget is alpha + delta_ratio.
- Report both point estimate and interval; no selective reporting of successful seeds.

## 8. Scale-up decision tree

```text
W0 audit + prior art
  |
  +-- fail / direct prior-art overlap --> close candidate
  |
  +-- pass
       |
       +-- E0 correctness fail --> stop E
       +-- P0 theorem/sampling fail --> stop P
       +-- S0 coverage/proof fail --> stop S
       |
       +-- smoke pass --> screening
              |
              +-- screening red flag --> debug under new protocol; no full run
              |
              +-- screening pass --> full simulation
                     |
                     +-- E1/E2 pass --> E3 real development --> E4 fresh confirm
                     +-- P1 pass --> P2 real development --> P3 fresh confirm
                     +-- S1 pass --> S2 real development --> S3 fresh confirm
```

No track depends on another track's success. A failed track does not stop the other two.

## 9. Stop rules and interpretation

- Any V-label leakage, base mutation, predictor/certificate mismatch or Z<-1: immediate STOP that track.
- Ratio-set coverage failure or non-finite W_max: STOP S; do not add epsilon to denominator.
- P adaptive sampling uses future labels or reuses adaptively oversampled labels as an unweighted global sample: STOP P.
- False-certificate CI exceeds registered gate: do not tune alpha after looking; audit theorem assumptions and stop if unexplained.
- Positive controls fail: do not scale real data.
- Confirmation fails: preserve negative result; no retuning and relabelling it as confirmation.
- A result that beats F_frozen but loses to LGB_retrain_HS at similar cost is not a strong practical win.
- A high abstention rate is not hidden; it is a utility limitation.
- A narrow confidence set that only works under exact piecewise-constant ratios is not a general density-ratio solution.

## 10. Files and code constraints

All new code and test artifacts live under `research_v5/`. Do not modify:
- `ecl/` or `ecl/_reference/`;
- `ops/kq.py` or old execution loop;
- production defaults or global project state.

Reuse read-only:
- `ecl/evalue.py`: `MixtureBettingEProcess`, `DEFAULT_GRID`, `log_threshold`;
- `ecl/losses.py`: `HuberLoss`, especially `diff_bound`;
- `ecl/candidates.py`: `Spec`, `base_library`, `make_block`, `pair_library`;
- `ecl/core.py`: cross-fit and path logic as reference only; its default `decision_function` starts from `f0_`, so it cannot be used unchanged for frozen-base prediction.

## 11. Important interpretation limits

1. Passing E0/E1 proves implementation consistency and calibration under the registered assumptions; it does not prove novelty.
2. Passing E2/E3 shows utility only on the tested structures/tasks; it does not establish universal superiority to LightGBM or XGBoost.
3. P's IUT theorem is standard logic; novelty, if any, must come from a genuinely useful predictable allocation strategy with valid sampling and label-cost reduction.
4. S's finite-bin ratio confidence set only supports the piecewise-constant ratio model. Generalizing to continuous high-dimensional ratios requires a new coverage theorem.
5. If a theorem's assumptions cannot be justified for a real dataset, classify that dataset as stress/illustration, not certified evidence.

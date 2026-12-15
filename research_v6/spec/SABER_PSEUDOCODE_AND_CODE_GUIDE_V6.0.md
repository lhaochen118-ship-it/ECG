# SABER Pseudocode and Code Integration Guide V6.0

## 1. New directory

```text
research_v6/
  README.md
  protocol/
    global_config.json
    data_registry.json
    locks/
  common/
    seeds.py
    split.py
    provenance.py
    raw_writer.py
    betting_cs.py
    target_mass.py
    robust_lp.py
  saber/
    path_only_builder.py
    partition.py
    support_gate.py
    local_patch.py
    shift_penalty.py
    certificate.py
    adaptive_allocation.py
    predictor.py
  experiments/
    w0_prior_art.py
    w1_correctness.py
    w2_synthetic.py
    w3_development.py
    w4_confirmation.py
    run.py
    reduce.py
  tests/
    test_path_isolation.py
    test_huber_bound.py
    test_shift_penalty.py
    test_betting_cs.py
    test_target_mass.py
    test_robust_lp.py
    test_post_selection.py
    test_support_gate.py
    test_predictor_equality.py
  results/
    raw/
    summaries/
    reports/
```

## 2. Repository integration

Read-only:
- `research_v5/track_e/frozen_base_crb.py`
- `research_v5/common/core.py`
- `research_v5/common/eproc.py`
- `ecl/losses.py`
- `ecl/candidates.py`
- `research_v5/results/E3b-REAL/FULL_RESULT.md`

Do not modify these files.

### Critical API rule

```python
class SABERPathOnlyBuilder:
    def fit_path(self, frozen_base, X_S, y_S, bins, config):
        # No X_V or y_V argument exists.
        # Fit and select G using S only.
        # Return G, M_by_bin, path metadata and hashes.
        ...
```

Do not call V5 `fit_frozen` to create G because it consumes V labels and globally certifies a checkpoint.

## 3. Betting lower-CS pseudocode

```text
lower_cs(D, B, alpha, lambda_grid, lambda_weights):
    if B == 0: return 0
    if no observations: return -B

    log_e(theta):
        z = (D - theta) / (B + theta)
        assert min(z) >= -1 - tolerance
        for lambda in lambda_grid:
            logM[lambda] = sum(log1p(lambda * z))
        return logsumexp(log(lambda_weights) + logM)

    threshold = log(1 / alpha)
    lo = -B + epsilon
    hi = B
    if log_e(lo) < threshold: return -B

    repeat 80 times:
        mid = (lo + hi) / 2
        if log_e(mid) >= threshold: lo = mid
        else: hi = mid
    return lo
```

Use float64, stable `log1p`, stable `logsumexp`, and fixed lambda weights. Never tune the lambda grid on V labels.

## 4. Target-mass LP pseudocode

```text
robust_mass_min(l, q_low, q_high):
    q = copy(q_low)
    remaining = 1 - sum(q)
    order = stable_argsort(l)  # smallest gain first
    for j in order:
        add = min(q_high[j] - q[j], remaining)
        q[j] += add
        remaining -= add
        if remaining <= tolerance: break
    assert abs(sum(q) - 1) <= tolerance
    assert q_low <= q <= q_high
    return dot(q, l), q
```

Cross-check against `scipy.optimize.linprog` and brute-force vertices for J≤5.

## 5. Local-scale selection

```text
for each bin j:
    if support_gate[j] is false:
        a[j] = 0
        continue

    best_score = 0
    best_scale = 0
    for a in positive_scale_grid:
        score = L[j,a] - kappa[j,a]
        if score > best_score + tie_tolerance:
            best_score = score
            best_scale = a
        elif abs(score-best_score) <= tie_tolerance:
            best_scale = min(best_scale, a)
    a[j] = best_scale
```

The zero scale is an exact fallback and must never be removed.

## 6. Predictor/certificate identity

Certificate and deployment code must call one shared pure function:

```python
def apply_local_patch(F_pred, G_pred, bin_id, scale_by_bin, cap_by_bin):
    out = np.asarray(F_pred, dtype=np.float64).copy()
    for j in range(len(scale_by_bin)):
        mask = (bin_id == j)
        if np.any(mask):
            out[mask] += scale_by_bin[j] * np.clip(
                G_pred[mask], -cap_by_bin[j], cap_by_bin[j]
            )
    return out
```

Use the exact same operation order in certification and inference. Assert equality on V predictions before deployment.

## 7. Adaptive allocation (optional)

```text
after a fixed pilot in each active bin:
    compute current LP minimizer q_star
    priority[j] = q_star[j] * B_j / sqrt(n_j + 1)
    choose argmax priority with deterministic tie-break
    request a fresh source label conditional on selected bin
    update relevant bin streams
```

For offline finite data, either freeze n_j before opening labels or implement a valid without-replacement confidence sequence. Do not use the iid proof for without-replacement sampling.

## 8. Data split checks

- H/S/V/T disjoint by row and group ID.
- Temporal tasks split by contiguous blocks; no random row split across time.
- U_T^mass labels do not exist or are not loaded until final target evaluation.
- If partition uses U_T^design, U_T^mass is independent.
- No target labels influence partition, support gate, G, M_j, scale grid or L_w.

## 9. Raw output schema

Every raw unit includes:
- job_id, test_id, replicate_id, seed;
- code_sha, protocol_hash, config_hash, data_hash;
- H/S/V/T counts and per-bin counts;
- q intervals and LP optimizer;
- L_w, h_j, kappa_j, B_j,a;
- lower CS values for every bin/scale;
- selected local scales;
- LCB_T, gamma and certificate state;
- target Huber gain, RMSE, MAE after T is opened;
- runtime, peak RAM, status and failure reason.

Use null for undefined metrics. Never drop failed units.

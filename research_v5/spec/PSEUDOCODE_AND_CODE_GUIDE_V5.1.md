# ECG / EGC — V5.1 Pseudocode and Code Guide

This document gives implementation-level guidance. All files are to be created under `research_v5/`; do not modify `ecl/`.

## 1. Proposed directory layout

```text
research_v5/
  README.md
  protocol/
    global_config.yaml
    locks/
      W0_PROTOCOL_SHA256.txt
  common/
    seeds.py
    splits.py
    provenance.py
    metrics.py
    eprocess_adapter.py
    raw_writer.py
  track_e/
    frozen_base_crb.py
    test_frozen_base_crb.py
    null_calibration.py
    positive_controls.py
    real_dev.py
  track_p/
    pareto_iut.py
    adaptive_allocation.py
    test_pareto.py
    simulation.py
  track_s/
    ratio_set.py
    robust_certificate.py
    test_ratio_set.py
    simulation.py
  experiments/
    registry_v5_1.json
    run_unit.py
    reduce_results.py
  results/
    raw/
    summaries/
    reports/
```

## 2. Repository components to reuse

| Existing path | Reuse | Do not do |
|---|---|---|
| `ecl/evalue.py` | `MixtureBettingEProcess`, `DEFAULT_GRID`, `log_threshold` | Do not change its implementation |
| `ecl/losses.py` | `HuberLoss.from_targets(y_S)`, `loss`, `diff_bound` | Do not claim Huber certificate implies RMSE |
| `ecl/candidates.py` | `Spec`, `base_library`, `make_block`, `pair_library` | Do not add candidates to production library |
| `ecl/core.py` | Read as reference for `_crossfit`, `_advance_folds`, `_fit_block`, `_certify_path` | Do not call `ECL.predict()` unchanged: it starts at `f0_` |
| `tests/test_evalue.py` | Mirror direct-product / Monte Carlo tests | Do not treat old tests as V5 proof |
| `tests/test_equivalence.py` | Project rule that optimized production code must remain equivalent | Do not modify reference implementation |
| `bench/synth.py` | Existing generators as immutable references | Add V5-specific generators in `research_v5/` |

## 3. Common e-process adapter

For any paired gain D with known lower bound `D >= -B` and null `E[D] <= margin`, use:

```python
def normalize_gain(D, margin, lower_bound):
    # lower_bound is B >= 0 such that D >= -B
    denom = lower_bound + margin
    if denom <= 0:
        raise ValueError("invalid lower-bound / margin combination")
    z = (D - margin) / denom
    if np.min(z) < -1.0 - 1e-10:
        raise ValueError("proved lower bound is violated: Z < -1")
    return np.maximum(z, -1.0)  # only removes floating-point roundoff
```

For E:
- `margin=gamma >= 0`;
- `B=delta_H*M`.

For P subgroup:
- `margin=-epsilon_g`;
- `B=B_P`;
- require `B_P > epsilon_g`.

For S:
- `margin=gamma >= 0`;
- `B=W_max*B_S`.

Then:

```python
from ecl.evalue import MixtureBettingEProcess, log_threshold

proc = MixtureBettingEProcess()
for z_i in z_stream:
    log_e = proc.update(float(z_i))
    if log_e >= log_threshold(alpha_level):
        certified = True
        break
```

Use a fixed lambda grid (the repository's `DEFAULT_GRID`) frozen before validation. Do not optimize lambda on V and then use that same optimized lambda as if pre-specified.

## 4. Track E — FrozenBaseCRB adapter

### 4.1 Required API

```python
class FrozenBaseCRB:
    def fit_frozen(self, base_model, X_S, y_S, X_V, y_V):
        # F is already trained on H. Never call base_model.fit here.
        ...
    def decision_function(self, X):
        # Return F(X) + exact certified clipped residual segment.
        ...
    def predict(self, X):
        return self.decision_function(X)
```

### 4.2 Fold state

Each outer fold k must initialise from the same frozen F, but residual blocks are trained only on the complement:

```python
self._fold_state = []
for train_idx, heldout_idx in self._folds:
    self._fold_state.append({
        "tr": train_idx,
        "te": heldout_idx,
        "u_tr": base_S[train_idx].copy(),
        "u_te": base_S[heldout_idx].copy(),
    })
```

`u_tr/u_te` are predictions of F plus residual steps learned without the held-out fold. The base F itself is trained only on H and is fixed.

### 4.3 Greedy path pseudocode

```text
build_path(XS, yS, XV, family):
    initialise fold states from F(XS)
    uS = F(XS)
    path = []; incS = []; incV = []
    curve = [OOF risk of F]

    repeat up to max_steps:
        for each candidate spec:
            for each outer fold k:
                residual_train = negative_gradient(yS[train_k], u_tr[k])
                block_k = fit(spec, X_train_k, residual_train)
                correction_k = clipped_predict(block_k, X_heldout_k)
            eta = line-search on concatenated OOF predictions, using S only
            score candidate by OOF improvement on S
        choose best candidate using S only
        advance every fold state with its fold-specific block
        block_full = fit chosen spec on all S residuals
        H_full = S-only clipping bound
        stepS = eta * clip(block_full(XS), -H_full, H_full)
        stepV = eta * clip(block_full(XV), -H_full, H_full)
        append block_full, eta, H_full, stepS, stepV
        update uS and OOF path
    stop at minimum S-only OOF risk
    return fixed path and cumulative correction arrays
```

Do not fit a residual learner on all S and then evaluate it on the same S rows as if those predictions were OOF.

### 4.4 Certification pseudocode

```text
path and checkpoints are frozen from S
for checkpoint t in predeclared_geometric_checkpoints:
    M_t = quantile_S(abs(cumulative_patch_t), q=0.995)
    M_t = max(M_t, numerical_floor)
    patch_V = clip(cumulative_patch_t(V), -M_t, M_t)
    D_V = Huber(y_V, F(V)) - Huber(y_V, F(V)+patch_V)
    B_t = delta_H * M_t
    Z_V = (D_V - gamma)/(B_t + gamma)
    run fixed mixture e-process at level alpha / T_checkpoints

if no checkpoint crosses:
    steps = []
    predictor = F
else:
    select lowest V Huber loss among the simultaneously certified checkpoints
    freeze exact selected checkpoint and M_t

decision_function(X):
    base = F.predict(X)
    raw_patch = sum(selected step predictions)
    return base + clip(raw_patch, -M_t, M_t)
```

The certificate uses the same cumulative clipping expression as `decision_function`. A unit test must compare the two prediction vectors on V bit-for-bit (or exact float equality if the same operations/order are used).

### 4.5 Skeleton for a safe adapter

```python
import numpy as np
from sklearn.model_selection import KFold
from ecl.core import ECL
from ecl.losses import HuberLoss

class FrozenBaseCRB(ECL):
    def fit_frozen(self, base_model, X_S, y_S, X_V, y_V):
        self.base_model_ = base_model
        self._base_S = np.asarray(base_model.predict(X_S), dtype=float)
        self._base_V = np.asarray(base_model.predict(X_V), dtype=float)
        self.loss_ = HuberLoss.from_targets(np.asarray(y_S, float))
        self._folds = list(KFold(
            n_splits=self.n_folds, shuffle=True,
            random_state=self.random_state
        ).split(X_S, y_S))
        # _build_path and _init_folds must be overridden as described above.
        self._fit_path(
            np.asarray(X_S, float), np.asarray(y_S, float),
            np.asarray(X_V, float), np.asarray(y_V, float),
            self._base_S.copy(), self._base_V.copy()
        )
        return self

    def _init_folds(self, y_S):
        self._fold_state = []
        for tr, te in self._folds:
            self._fold_state.append({
                "tr": tr, "te": te,
                "u_tr": self._base_S[tr].copy(),
                "u_te": self._base_S[te].copy(),
            })

    # Override _build_path: copy ECL._build_path but set uS=self._base_S.copy()
    # and initialise fold states above. Keep the fold-specific path logic intact.

    def decision_function(self, X):
        X = np.asarray(X, float)
        u = np.asarray(self.base_model_.predict(X), float).copy()
        for a, b, M in self.segments_:
            segment = np.zeros(len(X), dtype=float)
            for step in self.steps_[a:b]:
                segment += self._step(step["block"], step["H"], step["eta"], X)
            u += np.clip(segment, -M, M)
        return u

    def predict(self, X):
        return self.loss_.output(self.decision_function(X))
```

This is a skeleton, not a drop-in complete implementation: `_build_path` must be copied/adapted from the current `ECL._build_path` and must use `self._base_S` as the starting predictor. Add a compatibility test against the exact current ECL helper signatures before relying on inherited private methods. If private-method coupling becomes brittle, copy the small path logic into `research_v5/track_e/` and import only `ecl.candidates` and `ecl.evalue`.

## 5. Track P — Pareto IUT and predictable allocation

### 5.1 E-process per component

```python
def feed_component(proc, gains, margin, B):
    z = normalize_gain(gains, margin=margin, lower_bound=B)
    for zi in z:
        proc.update(float(zi))
```

Global:
- feed only `global_stream`;
- margin `gamma_0`;
- lower bound `B_P`.

Group g:
- feed only `group_stream[g]`;
- margin `-epsilon_g`;
- lower bound `B_P`;
- require `B_P > epsilon_g`.

Accept iff:
```python
global_proc.log_wealth >= log_threshold(alpha) and all(
    group_proc[g].log_wealth >= log_threshold(alpha)
    for g in groups
)
```

Do not divide alpha by K for this IUT all-must-pass rule. Do not reuse the same oversampled subgroup labels as an unweighted global stream.

### 5.2 Adaptive bottleneck pseudocode

```text
pre-register m0, total group budget, per-group cap, g_floor and policy
give every group m0 iid conditional-on-group pilot observations
update each group's e-process

while budget remains:
    active = groups whose e-process has not crossed 1/alpha
    if active is empty: break

    for g in active:
        g_hat[g] = max over fixed lambda grid of
                   mean(log(1 + lambda * z_g on past observations))
        if g_hat[g] <= 0:
            mark as no-positive-growth; do not certify
        need[g] = max(0, log(1/alpha)-logE[g]) / max(g_hat[g], g_floor)

    choose active group with largest need[g]
    request next fresh label from that group's conditional stream
    update only that group's e-process

accept only if global process and every group process crossed
```

The allocation choice must be computed before the next label is read. The next sample must be fresh conditional on the selected group. The policy may stop early and abstain; stopping early cannot create a false acceptance.

## 6. Track S — finite-bin ratio confidence set

### 6.1 Executable helper

```python
from dataclasses import dataclass
import numpy as np
from scipy.stats import beta

class UncertifiableSupport(RuntimeError):
    pass

@dataclass
class HistRatioSet:
    w_lo: np.ndarray
    w_hi: np.ndarray
    p_lo: np.ndarray
    p_hi: np.ndarray
    q_lo: np.ndarray
    q_hi: np.ndarray
    delta: float

    @property
    def w_max(self):
        return float(np.max(self.w_hi))

def cp_interval(k: int, n: int, tail: float):
    if n <= 0:
        raise ValueError("sample size must be positive")
    lo = 0.0 if k == 0 else float(beta.ppf(tail, k, n-k+1))
    hi = 1.0 if k == n else float(beta.ppf(1-tail, k+1, n-k))
    return lo, hi

def build_hist_ratio_set(src_counts, tgt_counts, delta=0.025):
    src = np.asarray(src_counts, dtype=int)
    tgt = np.asarray(tgt_counts, dtype=int)
    if src.ndim != 1 or tgt.shape != src.shape or len(src) < 2:
        raise ValueError("source/target counts must be 1-D and same length")
    if np.any(src < 0) or np.any(tgt < 0) or src.sum() == 0 or tgt.sum() == 0:
        raise ValueError("invalid bin counts")

    J = len(src)
    # 2J two-sided intervals; each interval has total error delta/(2J).
    # Therefore each tail gets delta/(4J).
    tail = delta / (4.0 * J)
    p_lo, p_hi, q_lo, q_hi = [], [], [], []
    for j in range(J):
        pl, pu = cp_interval(int(src[j]), int(src.sum()), tail)
        ql, qu = cp_interval(int(tgt[j]), int(tgt.sum()), tail)
        p_lo.append(pl); p_hi.append(pu)
        q_lo.append(ql); q_hi.append(qu)

    p_lo = np.asarray(p_lo); p_hi = np.asarray(p_hi)
    q_lo = np.asarray(q_lo); q_hi = np.asarray(q_hi)
    if np.any(p_lo <= 0):
        raise UncertifiableSupport(
            "at least one source-bin lower confidence bound is zero; W_max is unbounded"
        )
    w_lo = q_lo / p_hi
    w_hi = q_hi / p_lo
    if not np.all(np.isfinite(w_hi)):
        raise UncertifiableSupport("non-finite W_max")
    return w_lo, w_hi, p_lo, p_hi, q_lo, q_hi

def robust_lower_gain(D, bin_id, w_lo, w_hi):
    D = np.asarray(D, float)
    b = np.asarray(bin_id, int)
    if D.shape != b.shape or np.any(b < 0) or np.any(b >= len(w_lo)):
        raise ValueError("invalid D or bin ids")
    lo = w_lo[b]
    hi = w_hi[b]
    # inf_{w in [lo,hi]} w*D: choose lo for D>=0, hi for D<0.
    return np.where(D >= 0, lo * D, hi * D)

def robust_z(D_lower, gamma, loss_gain_bound, w_max):
    denom = w_max * loss_gain_bound + gamma
    if denom <= 0:
        raise ValueError("invalid robust normalization")
    z = (np.asarray(D_lower, float) - gamma) / denom
    if np.min(z) < -1.0 - 1e-10:
        raise ValueError("robust Z lower bound violated")
    return np.maximum(z, -1.0)  # numerical roundoff only
```

No epsilon substitution for `p_lo=0`. No clipping `w_hi` to a convenient cap. If `W_max` is too large for useful power, report abstention / low power; do not silently change the target estimand.

### 6.2 Ratio-set simulation pseudocode

```text
for replicate in 1..R:
    choose fixed source bin probabilities p[1:J]
    choose target probabilities q[1:J]
    generate independent unlabeled U_S ~ Multinomial(Ns,p)
    generate independent unlabeled U_T ~ Multinomial(Nt,q)
    build W from simultaneous CP intervals
    record whether every true q[j]/p[j] lies in [wL[j],wU[j]]

    generate labelled source V iid from P_S
    generate paired gain D_i with conditional law depending on bin
    D_lower_i = inf_{w in W} w(bin_i)*D_i
    Z_i = (D_lower_i-gamma)/(W_max*B+gamma)
    run e-process at alpha

    generate sealed target test T_T from P_T
    open target labels only after certificate decision
    score actual target risk gain
```

The confidence set must be built from U_S/U_T, not from V labels. Under the theorem's exact piecewise-constant ratio assumption, `w*=q_j/p_j` for every x in bin j. If ratio varies inside a bin, the assumption is violated; S1-08 is a stress test outside the theorem, not a pass/fail proof of the main guarantee.

## 7. Test implementation templates

### 7.1 E0 leakage test

```python
def test_yv_cannot_change_proposal_or_path(make_case):
    case = make_case(seed=7)
    a = fit_frozen_crb(case.F, case.XS, case.yS, case.XV, case.yV)
    yV_perm = case.yV[np.random.default_rng(99).permutation(len(case.yV))]
    b = fit_frozen_crb(case.F, case.XS, case.yS, case.XV, yV_perm)

    assert hash_model(a.base_model_) == hash_model(b.base_model_)
    assert path_signature(a) == path_signature(b)
    assert np.array_equal(a.M_by_checkpoint_, b.M_by_checkpoint_)
    # Certificates may differ because they are allowed to use yV.
```

### 7.2 S0 pointwise inequality

```python
def test_robust_lower_is_below_true_weighted_gain(ratio_set, w_true, D, bins):
    covered = np.all(ratio_set.w_lo <= w_true) and np.all(w_true <= ratio_set.w_hi)
    assert covered
    lower = robust_lower_gain(D, bins, ratio_set)
    true_weighted = w_true[bins] * D
    assert np.all(lower <= true_weighted + 1e-12)
```

### 7.3 P0 no-lookahead allocation

```python
def test_allocator_does_not_peek(next_stream, history):
    choice = allocator.choose(history)
    # Change all future values; choice must remain identical.
    next_stream[:] = 1e9
    assert allocator.choose(history) == choice
```

## 8. Required outputs from every test

Each test writes:
1. `protocol.md` with hypotheses, assumptions, data, sample sizes, alpha/delta and gates.
2. `protocol.sha256`.
3. `raw/<test_id>.jsonl`, append-only.
4. `analysis.py` created before full results are opened.
5. `summary.json` with numerator/denominator, confidence intervals and failures.
6. `verdict.json`: PASS / FAIL / INCONCLUSIVE / ABSTAIN.
7. `REPORT.md` with exact claim scope and next allowed job.

Never label `ABSTAIN` as PASS. Never omit failures or timeouts.

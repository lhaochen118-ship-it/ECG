# D04-S protocol — latent low-dimensional mechanism discovery (LOCKED before the full run)

Runbook §7. Code: `sim_d04.py` (same commit). Synthetic part runs entirely on one Kaggle RTX kernel (CPU only,
1 thread per worker); real part entirely on the local 4-vCPU machine (one platform per comparison).

## Synthetic generators (fresh test set of 10,000 rows per unit; seeds 70,000,000 + 1,000·g + 10·n_idx + s)
| ID | x | y | true B (d × r) |
|---|---|---|---|
| G01 rotated ridge | N(0, I_100) | sin(2u1) + 0.5 u2² + ε, u = Bᵀx | random orthonormal, r = 2 (seeded, saved) |
| G02 pure XOR | x1, x2 ∈ {±1}, x3…x20 ~ N(0,1) | y = 1[x1x2 > 0], labels flipped w.p. 0.1 | e1, e2 (r = 2) |
| G03 multiplicative | N(0, I_20) | x1x2 + 0.5 x3x4 + ε | e1…e4 (r = 4) |
| G04 sparse 3-way | N(0, I_20) | x1x2x3 + ε | e1…e3 (r = 3) |
| G05 nuisance, d = 200 | N(0, Σ): dims 4–200 correlated in blocks of 10 (ρ = 0.5), dims 1–3 independent | tanh(2u1) + u2u3 + ε, u = Bᵀx | B = first 3 columns of I rotated within dims 1–3 by a seeded orthonormal 3×3 matrix (r = 3); the other 197 dims are correlated nuisance |
ε ~ N(0, 0.3²). n ∈ {256, 1,024, 4,096}; seeds s = 0, 1, 2. Stress: G05 with d = 500 at n = 1,024 only (after the
main run, reported separately). Primary risk: test MSE (G01, G03–G05); Brier score on P(y = 1) (G02).

## Methods (hyperparameters fixed here; no tuning on test)
- **B0** current EGC (regression `EGC`, XOR `EGCClassifier`), defaults, n_train capped at 2,000 (historical cap).
- **B1** LightGBM: ≤ 2,000 trees, lr 0.05, 31 leaves, early stopping on a 15 % inner validation split.
- **B2** MLP: d→256→256→1 (SiLU), Adam lr 1e-3, weight decay 1e-4, full batch, ≤ 2,000 steps, early stop on 15 %
  inner validation (patience 200).
- **B3** RFM (recursive feature machine): Laplace kernel exp(−‖x − z‖_M / 10), ridge 1e-3, 5 AGOP iterations,
  M ← AGOP normalised to trace d; diagonal M when d > 2,000; iteration chosen by inner validation.
- **M1** sparse multi-index learner: f(x) = g(Bᵀx), B ∈ R^{d×r}, g = MLP r→64→64→1 (SiLU); loss + λ Σ_j ‖B_j‖₂
  (group lasso on rows, λ = 1e-3); Adam lr 3e-3, full batch, ≤ 2,000 steps, early stop on 15 % inner validation;
  rank r ∈ {1, 2, 4} chosen by inner-validation loss.
- Ablations: **M1-r1 / M1-r2 / M1-r4** (fixed rank), **M1-rand** (B fixed random orthonormal, rank chosen as in
  M1), **M1-dense** (λ = 0), **M1-linhead** (g linear).
- Subspace recovery (M1, its ablations, RFM with rank = true r): capture = ‖P̂ B‖²_F / r ∈ [0, 1], where P̂ projects
  onto the estimated subspace (rank r̂); chance level = r̂ / d.

Optimisation details for both torch learners (B2, M1 family), fixed after the smoke run (XOR stuck at the
initial plateau, validation loss flat at chance): no early stopping before step 500; M1's B initialised as a seeded
random orthonormal matrix.

## Real tasks (screen partition, registered splits `lib/tasks.py`, reps 0–2)
bioresponse (d = 1,776 dense), ova_breast (d > n), santander_value (sparse, regression), hiva_agnostic (sparse;
multiclass in the manifest → only B1 runs; M1/B2/B3 are binary/regression implementations, recorded NOT_RUN).
EGC: NOT_RUN on all four (d > 300, G0-C envelope). Primary: manifest metric (logloss / rmse).

## Gate
High-dimensional regimes: G01 (d = 100) and G05 (d = 200), each n.
- **PASS:** in at least one (generator, n) of these regimes, M1 mean risk is ≥ 5 % below the strongest baseline
  (min over B0–B3), with all 3 seeds in the same direction, **and** M1's subspace capture ≥ max(0.5, 5 × chance) in
  all 3 seeds there, and capture is above M1-rand's in all 3 seeds.
- **FAIL:** RFM (B3) is at least as good as M1 in every high-dimensional (generator, n), or M1 never reaches the
  capture threshold.
- Otherwise **INCONCLUSIVE**. Real tasks and the low-dimensional generators are reported, not gated.

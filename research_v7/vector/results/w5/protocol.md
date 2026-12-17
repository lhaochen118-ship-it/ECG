# W5 — next-batch ideas after W3 (DEVELOPMENT; registered 2026-12-17 before any W5 result)

Scope: second use of the W3 development tasks (same splits/candidates as W3 and V7 X3). **No confirmatory claim.**
Confirmation still needs fresh families (W4, owner).

## Ideas tested (NEXT_BATCH_VECTOR.md 1, 4, 5, 9 and the W3b follow-up)
Common setup:
- Clipped directions: |d_k| ≤ M_k = q.995|d_k| on S.
- φ = [1, d]/√(K+1).
- R = 2‖θ_S‖ (ridge on S residuals).
- ε_S = ε_T = .02, λ0 = 1e-3, σ = .5 (declared, worst case for [0,1]).
- Status DECLARED_SENSITIVITY.
- Outcome = TE gain (clipped squared loss, transformed scale) of the clipped candidate f + D_c a.

| arm | idea | claim |
|---|---|---|
| **vec5_eb_pop (PRIMARY)** | A: T5-EB variance-adaptive population terms (lemma in `experiments/w5_batch.py` docstring) on a batch certificate, coord geometry | population, α .04 + δ .01 |
| vec5_eb_pop_sigS | A with declared σ = min(.5, 1.5 sd(S residual)) (sensitivity, not certified) | population |
| vec5_bins_eb_pop | B: φ = one-hot of 5 F-quantile bins (edges from f on S), R from θ_S on bins; T5-EB | population |
| vec5_bins_batch | B in batch mode | batch on M, α .05 |
| vec5_union_batch | C: union geometry {ball_opt, coord} at α/2 each | batch, α .05 |
| vec5_clip_batch | E: reproduction of W3b `vecb_clip_batch` | batch, α .05 |

Diagnostics (D, report only):
- sd(d_k) on M, M_k;
- range constant t_b (old T5) vs EB t_b;
- plug-in gain 2b̂_k − Q_kk and 2·penalties at the vertices;
- R (both φ), σ_S;
- margin_batch_k = b̂_k − pen_k(e_k), the batch ray margin;
- m_needed = m (t_b,k / margin_k)², the target sample size at which the EB population term would let vertex k deploy
  (t_b ~ 1/√m; added before the lock, report only).

Lemma coverage (W5-01):
- Population = the empirical distribution of all rows of each of the 8 tasks (E3b bike/wind + 6 IID), with m_T := y′.
- Samples of size |M| are drawn iid from it, with clipped directions from the seed-0 candidates.
- 2000 reps per task (4 blocks of 500).
- A miss is any |b_U − b_pop| > t_b or |Q_U − Q_pop| > T_Q.

## Pass conditions (frozen; analysis.py)
| test | condition |
|---|---|
| W5-01 | every task: CP 95% upper of the simultaneous miss rate ≤ δ + .01 = .02 |
| W5-02 | PRIMARY harmful (deploy and TE gain < 0) ≤ 1 per design-task (10 seeds) |
| W5-03 | PRIMARY utility: ≥ 1 of 4 temporal design-tasks with deploys ≥ 5/10 and median TE gain > 0 |
| W5-04 | PRIMARY R3-03 replica: ≥ 5/8 task medians > 0 (6 IID + 2 E3b) |
| W5-05 | every secondary arm: harmful ≤ 1 per design-task (else flag); deploys and medians reported |
| W5-06 | diagnostics reported (no threshold) |
| W5-07 | vec5_clip_batch a == `w3b_arms.vecb_clip_batch.a` of the W3 recheck with the final code (`results/w3/raw/recheck_final_code`) on every overlapping unit (exact), AND vs the stored W3 full rows: identical deploy decision and |Δ TE gain| <= 1e-6 |

- GATE_W5_VALID = W5-01 ∧ W5-02 ∧ W5-05 ∧ W5-07.
- GATE_W5_UTILITY = W5-03.

D-033 class per arm (registered):
- FAIL: any harmful flag (> 1 per design-task).
- STRONG_POS: deploys ≥ 5/10 with median > 0 on ≥ 2 design-tasks.
- POS: the same on exactly 1 design-task.
- MILD_NEG: 0 such design-tasks but ≥ 1 deployment.
- NEG: 0 deployments.

Levels: smoke (3 design-tasks × 1 seed, 100 lemma reps) → screening (3 seeds) → review → LOCK → full (10 seeds).

## Amendment W5-A1 (2026-12-17, after smoke, before screening and lock; reason: reproducibility, not outcome)
The smoke found that vec5_clip_batch differed from the stored W3 value by 3e-7 on one unit (bike E3 seed 0). The data were
identical. The cause: cvxpy 1.9.4 solves with `warm_start=True` by default and re-uses the Clarabel solver through
`update()`, so a cached DPP problem's solution depended on which problem had been solved before it.
- Fix: `core/optimizer.py` now solves with `warm_start=False`. All W0–W3 locks were re-locked with a note.
- W5-07 now compares exactly against a re-run of W3 full with the final code, and with identical deploy decisions plus |Δ TE gain| <= 1e-6 against the stored W3 rows (the W3 recheck,
  `results/w3/RECHECK_FINAL_CODE.md`, showed |Δa| up to 9.9e-5 but |Δ gain| <= 2.4e-7 and 0 changed decisions).

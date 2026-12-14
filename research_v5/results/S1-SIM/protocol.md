# S1-SIM — finite-bin shift-robust target-risk certification (S1-01..S1-10)

Track S, wave W2. Registered 2026-12-14 before any S1 result. Code: `track_s/ratio_set.py` (verbatim copy of the
spec reference + error-budget check), `track_s/sim.py`, `experiments/s_jobs.py`.
alpha = .025, delta_ratio = .025 (total .05), gamma = 0, B_S = 1, CP tails delta/(4J), ABSTAIN if any pL = 0
(no epsilon, no clipping). Ratio set from independent unlabeled U_S, U_T only; V labels never touch W.
Comparators at equal total error .05: unweighted source e-process (diagnostic, not target-valid), plug-in
q_hat/p_hat weighting (heuristic; undefined -> abstain if an empty source bin), oracle true w* (reference).

Design: bins j = 1..J; source p, target q; last bin has ratio r = q_J/p_J with q_J = .3 (others share the rest
equally); D two-point with bin mean m_j; last-bin mean -.3 (patch hurts where target mass grows); other bins' mean
set so the TRUE target gain E_T[D] equals the registered value (adversarial: source gain > target gain).

| ID | r | target gain | kind |
|---|---|---|---|
| S1-01 | 1 (no shift) | 0 (null) | core |
| S1-02 | 2 | 0 | core |
| S1-03 | 5 | 0 | core |
| S1-04 | 10 | 0 | core |
| S1-05 | 2 and 5 | +.10 (alt) | core |
| S1-06 | 2 and 5 | -.05 (null below gamma) | core |
| S1-07 | 2 (+.20) and 1 (+.10) | alt | core (comparators) |
| S1-08 | 2, within-bin varying ratio + varying m(u) | 0 (true target law) | stress |
| S1-09 | 2, concept shift (last-bin target mean lower by .2) | 0 | stress |
| S1-10 | rare source bin p_J = 5e-5 (q_J=.05) and 1e-3 (q_J=.05) | 0 | stress |

Sizes: smoke n_U_S = n_U_T = 500, n_V = 500, J = 2; screening 2,000 / 1,000, J = 2, 4; full 10,000 / 5,000,
J = 2, 4, 8 (stress: J = 2, 4). Replicates: smoke 100, screening 500, full 5,000 (core) / 1,000 (stress).
Sealed target test T_T (n = 5,000 full) is drawn only after all certificate decisions.

Gates (full only):
1. every core design: CP lower of simultaneous W coverage (among non-abstaining reps) >= .965;
2. every core null design (S1-01..04, S1-06): CP upper of robust false certificate <= .06;
3. robust power >= .5 under at least two distinct true shifts (r = 2 and r = 5) in S1-05/S1-07 alternatives;
4. not completely dominated: in at least one alternative, robust power >= .5 x oracle power;
5. S1-10: abstain iff some source-bin count is 0, finite W_max otherwise (100% of reps).
S1-08/S1-09 are outside the theorem: reported as failure boundaries, never as robustness claims.

## Amendment A1 (2026-12-14, after screening, BEFORE any full run)
Screening (n_U = 2,000, n_V = 1,000) showed the robust pointwise envelope D_lower_i = inf_w w(X_i) D_i has
almost no power with two-point {-1,+1} gains (every negative D is charged w_U and every positive D w_L, so the
penalty scales with E|D| = 1, the maximum). Spec §2 allows choosing a reasonable config at screening. Added, without
removing or changing any registered design or gate:
* S1-05 alternatives `r2|alt0.10|lownoise`, `r5|alt0.10|lownoise`: D = m_j + 0.3 x Rademacher (same bins, same
  adversarial bin means, B_S still 1 — the a-priori bound is not tightened);
* S1-06 nulls `r2|null|lownoise`, `r5|null|lownoise` (target gain exactly 0), which enter the false-certificate and
  coverage gates like every core null.
Gate 3 is evaluated over all S1-05/S1-07 alternatives (original two-point AND low-noise); the two-point results are
reported in full regardless.

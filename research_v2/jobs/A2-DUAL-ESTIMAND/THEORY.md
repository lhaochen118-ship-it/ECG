# A2 — participant-average estimand: bounded-increment e-process (direct corollary; no novelty claim)

Setting. Groups g = 1, 2, … are i.i.d. (or, more generally, E[· | F_{g−1}] below holds conditionally), group size
N_g ≥ 1, row gains d_gi ∈ [−L, L]. S_g = Σ_i d_gi. Δ_C = E[S_g / N_g], Δ_P = E[S_g] / E[N_g].

Proposition A2. Suppose N_g ≤ N_max a.s. with N_max known in advance. For c ∈ ℝ put
Z_g(c) = (S_g − c N_g) / (N_max (L + |c|)). Then Z_g(c) ∈ [−1, 1], and under H0(c): Δ_P ≤ c we have
E[Z_g(c) | F_{g−1}] = (E[S_g] − c E[N_g]) / (N_max(L + |c|)) = E[N_g](Δ_P − c)/(N_max(L+|c|)) ≤ 0, so the D10
mixture (or any predictable bet in [0, 1)) on Z_g(c) is a nonnegative supermartingale and Ville gives
P(∃g: W_g(c) ≥ 1/α) ≤ α. Inverting over c (α/2 per side) gives a two-sided confidence sequence for Δ_P; inverting
the per-group means (S_g/N_g − c)/(L + |c|) gives one for Δ_C. Proof: |S_g − cN_g| ≤ N_g(L + |c|) ≤ N_max(L + |c|).
(The scale must be N_max(L + |c|), not N_max·L — R0-PRIOR remark; sim_a2.py uses (1+|c|) with L = 1.)

What fails without a known cap.
1. If N_g can exceed N_max, Z_g(c) < −1 is possible; clipping at −1 raises E[Z] and can turn H0 into an apparent
   positive drift (anti-conservative). Halting at the first oversized group, or dropping oversized groups, tests
   E[S_g 1{N_g ≤ N_max}] — a different quantity, which in the reversal design (small groups positive, large groups
   negative) is positive while Δ_P < 0. sim_a2.py cell S5 measures exactly these three failure modes.
2. With unbounded N_g and no tail/moment assumption there is no bounded-increment supermartingale for Δ_P; one needs
   either a cap, a moment bound for heavy-tailed betting (e.g. variance-based / Catoni-type confidence sequences), or
   an asymptotic ratio estimator (Lindon 2026, asymptotic cluster-robust e-process) labelled as asymptotic.
3. A plug-in ratio Σ S_g / Σ N_g with a normal or bootstrap interval is a fixed-sample diagnostic, not anytime-valid.

Cluster-average vs participant-average are different targets when N_g is informative (reversal: Δ_C = +.175,
Δ_P ≈ −.0286); reports must show both and never swap weights.

# D10 — unit-level anytime-valid certification: theorem, proof, scope

## Setting (matches `G0-B/sim.py` hooks used by M1)
- Data are independent units u (rows, sources, groups, entities); rows inside a unit may be arbitrarily dependent.
- S/V split is **unit-disjoint**; everything fitted (memory reference f_ref, candidate path, checkpoints,
  clipping constants M, H) is a function of S only. Let F_0 = σ(S).
- Order the V units by a permutation π drawn independently of the data: u_1, …, u_G.
- For checkpoint c with move bound M_c and loss L that is Lipschitz with D_i ∈ [−B_c + γ, B_c − γ]
  (EGC: B_c = diff_bound(M_c) + γ), the row statistic is z_i = (D_i − γ)/B_c ≥ −1 where
  D_i = L(y_i, f_ref(x_i)) − L(y_i, f_ref(x_i) + clip(Δ_c(x_i), −M_c, M_c)).
- **Unit statistic** Z_j = (1/n_{u_j}) Σ_{i∈u_j} z_i. Since every z_i ≥ −1, Z_j ≥ −1.
- Filtration F_j = σ(S, π, Z_1, …, Z_j).

## Null hypothesis (estimand)
H0(c): E[Z_j | F_0, n_{u_j}] ≤ 0 for every V unit, i.e. the **unit-weighted** expected improvement of checkpoint c
over the reference on a new unit is ≤ 0 (γ-margin included). (Row-weighted and unit-weighted estimands differ when
improvement correlates with unit size; the guarantee is for the unit-weighted one.)

## Theorem
Under independent sampling of units and H0(c), for a fixed grid Λ ⊂ (0, 1),
M_m = |Λ|⁻¹ Σ_{λ∈Λ} Π_{j≤m} (1 + λ Z_j) satisfies P(sup_m M_m ≥ 1/a | F_0) ≤ a.
With C checkpoints fixed given S, certifying c when M_m(c) ≥ C/α gives
P(any false certification | F_0) ≤ α, hence unconditionally.

## Proof
1. Given F_0 the candidate and reference are fixed functions. Units are independent and π is independent of the
   data, so Z_1, Z_2, … are conditionally independent given F_0 and Z_{j+1} is independent of F_j given F_0.
2. 1 + λ Z_j ≥ 1 − λ > 0, so each factor is positive; E[1 + λ Z_{j+1} | F_j] = 1 + λ E[Z_{j+1} | F_0] ≤ 1 under H0.
   Hence W_m(λ) = Π_{j≤m}(1 + λ Z_j) is a non-negative supermartingale with W_0 = 1.
3. A finite average of non-negative supermartingales with respect to the same filtration is one; Ville's inequality
   gives P(sup_m M_m ≥ 1/a | F_0) ≤ a.
4. Checkpoints (and their number C) depend on S only (geometric checkpoints of an S-only path, B07/N07 adaptive
   search included), so a union bound over the C checkpoints at level α/C controls the family-wise false
   certification at α. The selection of the reported checkpoint among certified ones (lowest V loss) does not
   enlarge this event. ∎

## What is NOT covered
- Dependence **between** units (temporal autocorrelation across blocks, N06; spatial spill-over): step 1 fails.
  N06 results are descriptive only; no temporal guarantee is claimed.
- V-adaptive choices (choosing candidates, M or the unit order after looking at V).
- Units defined incorrectly (a hidden shared source spanning two "units", e.g. near-duplicates assigned to
  different groups): the guarantee is for the declared unit.
- The row-weighted estimand; RMSE (only the certified loss: Huber / clipped log-loss).
- Predictions after refit on S∪V (RC-12).

## Counterexample: row-level validity fails under unit dependence
Let units have z_ig = b_g + e_ig with E[b_g] = E[e_ig] = 0, ICC ρ > 0, m rows per unit. The row-level process
treats the G·m rows as independent: E[1 + λ z | past rows] ≠ 1 + λ·0 once earlier rows of the same unit are
observed (E[z_{ig} | z_{i'g}] = ρ z_{i'g}), so W is not a supermartingale with respect to the row filtration;
positive within-unit correlation makes runs of same-sign increments that the betting process exploits.
Exact-duplicate split (G0-B B02) is the extreme case: 54 % false consolidations. D10-S power cases with δ = 0
quantify the inflation at ICC 0.3 for G = 20…200.

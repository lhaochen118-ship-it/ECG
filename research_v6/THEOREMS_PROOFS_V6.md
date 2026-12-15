# SABER V6.0 — Proofs of T1–T6 (written proofs; checked numerically in W1)

Notation as in `spec/SABER_RESEARCH_EXECUTION_SPEC_V6.0.md`. All bins B_j are measurable, disjoint and fixed before V labels.
Status at the end of each proof. T7 (optional) is proved in a restricted form. T8/T9 are **not claimed** (§T8).

---
## T3 — Huber / Lipschitz displacement bound
**Claim.** If ℓ(y,·) is L-Lipschitz for every y and |f_a(x) − F(x)| ≤ a·M_j on B_j, then |D_{j,a}(x,y)| ≤ L·a·M_j.
**Proof.** D = ℓ(y,F(x)) − ℓ(y,f_a(x)), so |D| ≤ L|F(x) − f_a(x)| = L·a·|clip(G(x),−M_j,M_j)| ≤ L·a·M_j.
Huber loss with threshold δ has derivative ψ(r) = clip(r,−δ,δ) in the prediction, so |ψ| ≤ δ and ℓ is δ-Lipschitz (L = δ). ∎
**Contract:** the certificate and the deployed predictor use the same expression, `apply_local_patch`. A0-19 checks this bit-for-bit on 100k rows, and
certify() asserts it on every deploy. **Status: PROVED** (and A0-05: 0/10⁶ violations).

## T1 — Conditional target-risk transfer
**Assumptions.** (A1) P_T(Y|X) = P_S(Y|X) for P_T-a.e. x in active bins. (A2) P_T^X(·|B_j) ≪ P_S^X(·|B_j). (A3) w = dP_T^X/dP_S^X satisfies
0 < a_j^w ≤ w(x) ≤ b_j^w < ∞ P_S-a.s. on B_j, with b_j^w/a_j^w ≤ e^{L_w h_j}. |D_{j,a}| ≤ B (T3). P_S(B_j) > 0.
**Proof.** Let m(x) = E[D_{j,a} | X=x]. m is a measurable version of the conditional expectation under P_S (regular conditional
distributions exist on a standard Borel space). By A1 the same m is a version under P_T on B_j. |m| ≤ B.
By A2 the target conditional law on B_j has density w(x)/E_S[w|B_j] with respect to the source conditional law. So
μ_T,j = E_S[w m | B_j]/E_S[w | B_j] and μ_T,j − μ_S,j = Cov_S(w, m | B_j)/E_S[w|B_j].
Grüss inequality (for random variables w ∈ [a^w,b^w] and m ∈ [−B,B] on one probability space):
|Cov(w,m)| ≤ ¼(b^w − a^w)(2B). Since E_S[w|B_j] ≥ a^w > 0:
|μ_T − μ_S| ≤ (b^w − a^w)·2B/(4a^w) = (B/2)(b^w/a^w − 1) ≤ (B/2)(e^{L_w h_j} − 1) = κ_{j,a}. ∎
*Remark (sufficient condition).* If log w is L_w-Lipschitz for a metric d on B_j and h_j = diam_d(B_j), then b/a ≤ e^{L_w h_j}.
**Status: PROVED.** Numerical check A0-06: 0/10⁶ violations, including adversarial two-level w aligned with m (max ratio |Δμ|/κ is
reported in the W1 summary).

## T2 — Exact-bin special case
If w ≡ c_j on B_j (a.s.), then Cov_S(w,m|B_j) = 0, so μ_T,j = μ_S,j. This is the case L_w h_j = 0 of T1. ∎ **Status: PROVED** (A0-07).
*Prior art note:* "Model B′" in Certify-or-Refuse (Liu et al. 2026) uses piecewise-constant weights. T2 is not new.

## T4 — Simultaneous anytime coverage of the binwise lower CS
**Setting.** For each registered pair (j,a) with a>0, j active, consider the subsequence of V rows that fall in B_j, in their arrival
order: D_1, D_2, … with natural filtration F_i. Assume E[D_i | F_{i−1}] = μ := μ_S,j(a). This holds if V rows are i.i.d. from P_S: the
bin-j subsequence is then i.i.d. from P_S(·|B_j), because bin membership is a function of X only. It also holds under any predictable
sampling of bins (T7). And |D_i| ≤ B.
1. *Nonnegative factor.* For θ ∈ (−B, B], Z_i(θ) = (D_i − θ)/(B+θ) ≥ (−B−θ)/(B+θ) = −1, so 1 + λZ_i ≥ 1−λ ≥ 0 for λ∈[0,1].
2. *Supermartingale at the truth.* At θ = μ: E[1+λZ_i(μ)|F_{i−1}] = 1 + λ(E[D_i|F_{i−1}] − μ)/(B+μ) = 1. (If μ = −B, then D_i = −B a.s. and
   L ≤ μ trivially, because L ≥ −B and the supremum is over θ > −B. That case is excluded.)
3. *Mixture.* E_n(μ) = Σ_λ π_λ ∏_{i≤n}(1+λZ_i(μ)) is a nonnegative martingale with E_0 = 1 (a convex combination of martingales).
4. *Ville.* P(∃n: E_n(μ) ≥ 1/α_{j,a}) ≤ α_{j,a}.
5. *Monotonicity.* ∂Z_i/∂θ = −(B+D_i)/(B+θ)² ≤ 0, so each factor, and hence E_n(θ), is non-increasing in θ.
6. *Inversion.* L_n = sup{θ ∈ (−B,B]: E_n(θ) ≥ 1/α}. If L_n > μ, there is θ' > μ with E_n(θ') ≥ 1/α, so E_n(μ) ≥ E_n(θ') ≥ 1/α by 5.
   Hence {∃n: L_n > μ} ⊆ {∃n: E_n(μ) ≥ 1/α}. The returned value of the implementation (bisection) is always a θ with E_n(θ) ≥ 1/α, or −B. So
   it is ≤ the exact supremum, and the inclusion holds for it too.
7. *Union bound.* P(∃(j,a),∃n: L_{j,a,n} > μ_S,j(a)) ≤ Σ α_{j,a} = α. The allocation α/(|active|·K) is fixed before V labels: the active set
   depends only on U_S^design and S counts.
8. *Random sample counts.* n_j = number of V rows in bin j is random. The event in 7 is uniform over n, so it covers L at n_j, and at any
   stopping time. ∎
**Status: PROVED** under i.i.d. V (or the conditional-mean condition). **Not claimed** for dependent time series: the temporal W3 designs
randomise the V order within the deployment window, which is an exchangeability assumption that is reported, not proved.
Numerical checks: A0-09 (anytime false crossing ≤ .0196 for 3 laws), A0-12 (simultaneous miss .0004), A0-17, S1-17.

## T5 — SABER target-risk certificate
**Claim.** Assume A1–A3 on active bins, |D|≤B, U_T^mass ⫫ V and U_T^mass i.i.d. from P_T^X, and the bins/scales/L_w/thresholds are fixed before V.
Then P(Δ_T(a*) ≥ LCB_T) ≥ 1 − α − δ, and so P(LCB_T > γ ∧ Δ_T(a*) ≤ γ) ≤ α + δ.
**Proof.** Event E1 (T4): L_{j,a} ≤ μ_S,j(a) for all active j and positive a, probability ≥ 1−α. Event E2 (CP): q_j ∈ [q_j^L,q_j^U] for all j,
probability ≥ 1−δ. N_j ~ Bin(m,q_j) marginally, each side has tail δ/(2J), and there is a union over 2J one-sided events. On E1∩E2 (probability ≥ 1−α−δ):
for an active j with a_j*>0, μ_T,j(a_j*) ≥ μ_S,j(a_j*) − κ ≥ L − κ = l_j (T1 + E1). This holds for whichever scale was selected, because E1
covers all scales simultaneously. For a_j* = 0 or an inactive bin, D ≡ 0, so μ_T,j = 0 = l_j. Hence Δ_T(a*) = Σ_j q_j μ_T,j(a_j*) ≥ Σ_j q_j l_j ≥
min_{q∈Q} q·l = LCB_T, because the true q ∈ Q on E2. Inactive bins need no assumption: their patch is exactly zero. ∎
If L_w is estimated with failure probability δ_w, add δ_w (union bound). check_budget enforces α+δ+δ_w ≤ .05.
**Status: PROVED.** Checks: S1-15 (0 violations of LCB > truth on the covered event), S1-01/02/04 false-certificate rates.

## T6 — LP sharpness over the declared set
**Claim.** Given only q ∈ Q = {Σq=1, q^L ≤ q ≤ q^U} and μ_T,j ≥ l_j, inf Σ_j q_j μ_T,j = min_{q∈Q} q·l, and the greedy fill is a minimiser.
**Proof.** "≥": for every feasible (q, μ_T), Σ q_j μ_T,j ≥ Σ q_j l_j (q ≥ 0) ≥ min_Q q·l. "Attained": take q° = the LP minimiser and μ_T,j = l_j.
The pair is admissible: there is a target law with bin masses q° and bin-conditional mean gains l_j. Inside each bin, a two-point law over
values in [−B,B] with mean l_j exists because |l_j| ≤ B. So the bound cannot be improved using only this information.
Greedy optimality: start at q^L, then add the remaining mass r = 1 − Σq^L to coordinates in increasing order of l up to q^U. This is the
fractional-knapsack / exchange argument. Moving mass from a coordinate with larger l to one with smaller l never increases q·l, so any
feasible q can be turned into the greedy q without increasing the objective. Q is non-empty iff Σq^L ≤ 1 ≤ Σq^U (checked, fail-closed). ∎
**Status: PROVED.** A0-16: greedy = vertex enumeration = HiGHS on 10k random LPs.

## T7 — Predictable allocation validity (optional) — proved in restricted form
If at step i the bin J_i is F_{i−1}-measurable and, given J_i, the new row is a fresh draw from P_S(·|B_{J_i}) independent of the past,
then for each (j,a) the subsequence of rows with J_i = j satisfies E[D|past] = μ_S,j(a) (optional sampling of an i.i.d. stream). So T4 holds
at arbitrary stopping times. **Status: PROVED for fresh draws.** It does **not** cover sampling without replacement from a finite pool (T10,
not done). S1-16 uses fresh draws.

## T8/T9 — two-resource frontier — NOT CLAIMED
Not proved. Certify-or-Refuse (Liu et al. 2026, Thm 1) already gives a two-resource (n, m) map with a lower bound for selective risk.
Per kill criterion 4, the minimax/frontier claim is removed from V6. Only the empirical label-cost curves (S1-14, S1-16) are reported.

# C2-MIXING-THEORY — statements, proofs, counterexamples (S0, written before any C2 code)

Prior art (R0-PRIOR): route 2 is a direct corollary of Ville's inequality (Waudby-Smith & Ramdas 2024 Thm 1; Choe &
Ramdas Thm 3); route 1 is a close variant of Abélès–Clerico–Flynn–Neu 2025 (interleaved delayed blocks + union
bound). **No novelty is claimed for either theorem.** The value here is an exact, checkable statement of what D10
needs under between-group dependence, and what it cannot have.

## Setting
Units (groups) arrive in a fixed order t = 1, 2, ...; Z_t ∈ [−1, 1] is the unit statistic (D10: per-group mean of
the bounded loss difference). F_t = σ(Z_1, …, Z_t) (plus any independent randomisation fixed in advance).
Marginal null H0: E[Z_t] ≤ 0 for every t. D10's e-process W_t = (1/K) Σ_k Π_{s≤t} (1 + λ_k Z_s), λ_k ∈ (0, 0.9],
rejects when W_t ≥ 1/α. Ville needs E[Z_t | F_{t−1}] ≤ 0 (conditional null); the marginal null does not imply it.

## Counterexample 0 (D10 is not valid under dependence; blocking/thinning does not repair it)
Let Z_1 = ±1 with probability 1/2 each and Z_t = Z_1 for all t (perfect dependence). E[Z_t] = 0 (H0 holds).
On {Z_1 = 1}: W_t ≥ (1/K)(1.9)^t → ∞, so D10 rejects at a finite t (t = 7 for α = .05, K = 20:
(1/20)·1.9^7 ≈ 4.47 < 20; t = 10: 1.9^10/20 ≈ 30.7 ≥ 20). P(false promotion) = 1/2 ≫ α.
Any blocking/thinning of this sequence leaves every block mean equal to Z_1, so the same holds: dependence must be
bounded by an assumption, it cannot be removed by blocking alone.

## Route 2 — predictable conditional-drift envelope
**Assumption D(ε).** There are F_{t−1}-measurable ε_t ≥ 0 with E[Z_t | F_{t−1}] ≤ ε_t a.s. under H0.
**Proposition 2.** For predictable λ_t ∈ [0, 1), M_t = Π_{s≤t} (1 + λ_s Z_s)/(1 + λ_s ε_s) is a nonnegative
supermartingale with M_0 = 1, so P(∃t: M_t ≥ 1/α) ≤ α; the same holds for any mixture over a fixed grid of λ.
*Proof.* 1 + λ_s Z_s ≥ 1 − λ_s > 0 and 1 + λ_s ε_s ≥ 1, so M_t > 0. E[M_t | F_{t−1}] =
M_{t−1}(1 + λ_t E[Z_t|F_{t−1}])/(1 + λ_t ε_t) ≤ M_{t−1}. Ville's inequality gives the bound; a convex combination of
nonnegative supermartingales with the same filtration is one. ∎
**Where ε_t can come from (must be assumed, not estimated on V):** (a) a known Markov/AR envelope, e.g. for a sign
chain with E[Z_t | Z_{t−1}] = ρ Z_{t−1}, |ρ| ≤ ρ̄ known: ε_t = ρ̄ · max(Z_{t−1}, 0) works when ρ ≥ 0 (and
ρ̄|Z_{t−1}| in general); (b) a design fact (e.g. groups sampled independently ⇒ ε_t = 0, recovering D10).
Estimating ρ̄ or ε_t from the same validation sequence voids the guarantee (it is no longer predictable/known).
Cost: each factor is divided by 1 + λ ε_t, i.e. the effective drift is reduced by ≈ ε_t; with ε_t ≥ true positive
drift the test has no power. Exact finite-sample, anytime, but only under D(ε).

## Route 1 — β-mixing with blocks and gaps (finite horizon)
**Assumption M(β).** The unit sequence is β-mixing with a KNOWN envelope β(g) ≥ β-mixing coefficient at gap g.
**Construction.** Choose block length b ≥ 1, gap g ≥ 1 and horizon T_max (all fixed in advance). Keep blocks
I_j = {(j−1)(b+g)+1, …, (j−1)(b+g)+b}, j = 1, …, J with J = ⌊(T_max + g)/(b + g)⌋; discard gap units.
Block statistic Y_j = mean_{t∈I_j} Z_t ∈ [−1, 1]; run the D10 mixture on Y_1, …, Y_J at level α₁.
**Proposition 1.** Under H0 and M(β), P(the block test rejects at some j ≤ J) ≤ α₁ + (J − 1) β(g).
*Proof.* Berbee's coupling lemma applied sequentially (Doukhan 1994, Thm 1.2.1.1; Rio 2017) yields
Y*_1, …, Y*_J independent with Y*_j =ᵈ Y_j and P(∃ j: Y*_j ≠ Y_j) ≤ Σ_{j=2}^{J} β(g) = (J−1)β(g). Under H0
E[Y*_j] ≤ 0 and the Y*_j are independent, so the mixture on Y* is a nonnegative supermartingale: P(reject on Y*)
≤ α₁. On the coupling event the two runs coincide. ∎
**Consequences.** (i) α = α₁ + (J−1)β(g) must be met with a known envelope, e.g. geometric β(g) ≤ C r^g gives
g ≥ log((J−1)C/α₂)/log(1/r) for α₂ = α − α₁. (ii) The guarantee is for t ≤ T_max only: over an unbounded horizon
Σ_j β(g) diverges for fixed g, so gaps must grow (g_j ↑ with Σ_j β(g_j) < α₂) for an anytime statement.
(iii) Without a known envelope there is no finite-sample guarantee; plug-in estimates of β from V give at most an
asymptotic/empirical method and must be labelled so. (iv) Discarding gap units costs power: a fraction g/(b+g) of
units is thrown away.

## What is claimed
- Exact anytime validity under between-group dependence only under D(ε) (route 2) or M(β) with known envelope and
  finite horizon (route 1). Both are direct consequences of Ville's inequality / Berbee coupling; not novel.
- Without such an envelope, the honest conclusion is an impossibility statement for distribution-free validity
  (Counterexample 0) and, at most, asymptotic/empirical corrections labelled as such.

## S1 checks (check_c2.py)
1. Counterexample 0 numerically (D10 rejects with probability ≈ 1/2).
2. Two-state symmetric sign chain with stay probability p (E[Z_t|Z_{t−1}] = (2p−1)Z_{t−1}, β(g) = |2p−1|^g / 2):
   300 null reps per p ∈ {.8, .95}, horizon 200: unchanged D10, route 2 with ε_t = (2p−1)·max(Z_{t−1}, 0)
   (ρ̄ = 2p−1 known), route 1 with b = 5, g chosen from Proposition 1 with α₁ = α₂ = .025.
   Expected: D10 miscalibrated; routes 1–2 false promotion ≤ α (within MC error); also report Monte Carlo E[M_T] ≤ 1.
3. A positive-drift variant (P(Z=1) shifted) to show the power cost.
S2 (2000 null / 500 alternative reps in 2–3 regimes) only after this proof review.

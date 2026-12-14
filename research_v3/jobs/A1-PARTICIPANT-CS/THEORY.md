# A1-PARTICIPANT-CS — theory (written before code)

Setting. Groups g = 1, 2, … arrive sequentially; given F_{g−1} each group is an independent draw (N_g, d_g1..d_gN)
from a fixed law (the results only use conditional moments). N_g ≥ 1, row gains d_gi ∈ [−L, L]. S_g = Σ_i d_gi.
Estimand ΔP = E[S_g]/E[N_g] (participant average). For c ∈ ℝ: U_g(c) = S_g − c N_g; because E[N_g] > 0,
ΔP ≤ c ⇔ E[U_g(c)] ≤ 0. Always |U_g(c)| ≤ N_g (L + |c|).

Each test below is one-sided at level α for H0(c): ΔP ≤ c (the mirror test uses −U). Two-sided CS for ΔP: invert both
one-sided families at α/2, take the running intersection over time. One test per method; no family claim across
methods (they are compared, not combined).

P1 (P-ep, bounded cap, baseline; V2 A2 Prop.). Assumption A_cap: N_g ≤ Nmax a.s., Nmax known. Z_g = U_g/(Nmax(L+|c|))
∈ [−1, 1], E[Z_g | F_{g−1}] ≤ 0 under H0; any predictable bet λ_g ∈ [0, 1) gives a nonnegative supermartingale
Π(1 + λ_g Z_g); Ville ⇒ level α. Bets: D10 grid mixture (V2 P-ep) and aGRAPA (A3). Status: direct application of WSR.

P2 (EB-CS on the same Z). Same A_cap. WSR (2024) predictable plug-in empirical-Bernstein CS on X = (Z+1)/2 ∈ [0,1];
reject H0 when its lower bound > 1/2. Adapts to the variance of Z, not to the scale Nmax. Status: direct application.

P3 (Catoni-type test on U with a second-moment envelope; candidate). Assumption A_m2: E[N_g² | F_{g−1}] ≤ m2 with m2
known (no cap; N_g may be unbounded). Let ψ(x) = log(1 + x + x²/2) for x ≥ 0 and −log(1 − x + x²/2) for x < 0
(Catoni's influence function). Fact: ψ(x) ≤ log(1 + x + x²/2) for all x, and ψ is nondecreasing.
Put v(c) = m2 (L + |c|)² ≥ E[U_g(c)² | F_{g−1}] and a deterministic λ_g = sqrt(2 log(1/α) / (v g log(1 + g))).
Claim: W_t = Π_{g≤t} exp(ψ(λ_g U_g) − λ_g² v / 2) is a nonnegative supermartingale under H0(c).
Proof: E[exp ψ(λU) | F] ≤ E[1 + λU + λ²U²/2 | F] ≤ 1 + λ E[U|F] + λ² v/2 ≤ 1 + λ² v/2 ≤ exp(λ² v/2), using
E[U|F] ≤ 0 under H0 and λ ≥ 0. Ville ⇒ P(∃t: W_t ≥ 1/α) ≤ α. ∎
Why it can gain power: the effective scale is sqrt(m2)(L+|c|) instead of Nmax(L+|c|); for skewed group sizes
(lognormal N ≤ 200: sqrt(E N²) ≈ 20; Zipf) the ratio Nmax/sqrt(m2) is large. It loses when N is nearly constant
(balanced: sqrt(m2) = Nmax), where variance-adaptive betting (P1-aGRAPA, P2) should win.
Status: the supermartingale is the one-sided form of Wang & Ramdas (2023, Catoni-style CS) applied to U(c) with the
raw second moment; the reduction ΔP ≤ c ⇔ E[U(c)] ≤ 0 is elementary. → engineering / direct application unless S2
shows a power result beyond known CS; any paper claim would need a sharper (e.g. variance-adaptive, unknown-m2) result.

P4 (joint ratio CS). Under A_m2: Catoni CSs for μ_S = E[S] (second-moment bound L² m2 ≥ Var S) and μ_N = E[N]
(Var N ≤ m2), each at α/2 (two-sided α/4 per side when used for a two-sided ΔP interval); since μ_N ≥ 1 > 0 the set
{s/n : s ∈ CS_S, n ∈ CS_N} contains ΔP whenever both CSs cover (union bound ⇒ coverage ≥ 1 − α). For the one-sided test
of ΔP ≤ c (c ≥ 0) reject when lower_S > c·upper_N (c < 0: lower_S > c·lower_N). Status: direct corollary (union bound).

Baseline for the OTHER estimand (not a ΔP method): aGRAPA on the cluster mean (S_g/N_g − c)/(L+|c|) tests ΔC = E[S/N];
its rejections in ΔP-null cells with informative size are reported to show the estimand swap, not counted as errors of
ΔP methods.

Negative control (assumption violated, not gated): Pareto tail N (index 1.5, E N² = ∞) with (i) P-ep using a wrong cap
200 and Z clipped at −1 (V2 A5b-type estimand change) and (ii) P3 with the wrong envelope m2 = E[min(N,200)²].

Forbidden here (V3 rules): clipping losses at anchor quantiles; dropping/halting at oversized groups; using y_V or the
test cell to pick m2, Nmax or λ. m2 and Nmax are design constants declared in protocol.md.

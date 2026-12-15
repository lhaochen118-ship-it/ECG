# W2-SYNTH — protocol (V6.0 SABER, S1-01..S1-20)

Written and locked before screening/full. Before this, there was a 20-replicate code check of the base alternative (β=.45, g=.5, σ=1;
already certified at n=500) and a 5-replicate smoke run per test (code check only; never used to pick a design).

## Generator (exact analytic truth) — `research_v6/saber/synth.py`
x = (bin j, u∈[0,1]); metric |u−u'| inside a bin → h_j = 1, so the registered L_w·h = L_w. Source P(j)=p_j, u~U(0,1);
target P(j)=q_j, u ∝ exp(c_j u) (log-ratio oscillation |c_j|). F≡0, G≡g_j per bin (cap M_j=|g_j|).
y = β_j + s_j(u−½) + σ_j·e, e=±1, minus target drift d_j (concept shift only). Huber δ ≥ max|y|+max|g|, so
D_{j,a} = a g_j y − a²g_j²/2 exactly, with μ_S, μ_T in closed form. B_{j,a} = δ·a·M_j (T3).
Per replicate: U_S^design counts (m from p), S-row counts (n_V from p, for the gate), U_T^mass counts (m from q), V rows (n_V from p).
SABER: α=.025 split over (active bins × 4 positive scales), δ=.025 for the CP mass set, γ=0, grid {0,.25,.5,.75,1}, L_w as stated (default 0).
Gate: CP lower bound on source design mass ≥ .01 and n_S,j ≥ 30. Deploy iff CERTIFIED_IMPROVEMENT.
False certificate = deploy AND Δ_T(a*) ≤ 0 (exact truth).

## Baselines (same budget .05)
- **S_pointwise**: V5 S track, global a=1, CP ratio envelope (δ=.025) + betting (α=.025).
- **WLTT**: Almeida et al. 2025 = betting test of E_S[ŵ D] with plug-in histogram weights, level .05, global a=1. **WLTT-grid** = the same, Bonferroni over {.25,.5,.75,1}.
- **SABER_fixed** = SABER with grid {0,1}. **Oracle-bin** = SABER's l with the true q (diagnostic).
- S1-11 only: **V5 global** (betting at θ=0, a=1, level .05, no shift) and **EB fixed-n** (Maurer–Pontil, level .05).

## Registered designs (`designs()` in experiments/w2_synthetic.py) and reps
Notation: ALT = (g .5, β .45, σ 1); NULLB = boundary null β=.125g (μ_S(.25)=0, μ<0 for the other scales); U4 = uniform J=4;
P_DEC=(.4,.3,.2,.1), Q_INC=(.1,.2,.3,.4). Default n_V=2000, m=2000.
| Test | Designs | Reps (full) |
|---|---|---|
| S1-01 | null0 (β=0) and NULLB, U4, n∈{500,2000,5000} | 5000 each |
| S1-02 | heterogeneous null g=(.3,.5,.8,1.2), σ=(.5,1,1.5,2), β=.125g, P_DEC→Q_INC, n∈{500,2000,5000} | 5000 |
| S1-03 | ratio 17: p=(.85,.05,.05,.05), q reversed; ALT n∈{500,2000,5000}; NULLB n=2000 | 2000 |
| S1-04 | tilt c=L_w∈{.25,.5,1} (registered = true), s=−2; target-boundary null and ALT-equivalent | 2000 |
| S1-05 | true c∈{2,4} > registered L_w=.5, target-boundary null (stress) | 1000 |
| S1-06 | concept drift d_4∈{.3,.8}, q=(.1,.1,.1,.7), ALT source (stress) | 1000 |
| S1-07 | p_4=0, q_4=.4, bin 4 harmful (β=−.5), n∈{500,2000} | 2000 |
| S1-08 | q_4=.005, m∈{500,2000,10000} | 2000 |
| S1-09 | bins 1–3 NULLB, bin 4 β=.6; p=(.3,.3,.3,.1), q=(.15,.15,.15,.55); n∈{500,2000,5000} | 2000 |
| S1-10 | bins 1–2 ALT, bins 3–4 β=−.3, U4, n∈{500,2000,5000} | 2000 |
| S1-11 | J=2, g=.2, β=.12, σ=.2, n∈{500,2000,5000} | 2000 |
| S1-12 | σ=3: ALT and NULLB, n∈{2000,5000} | 2000 |
| S1-13 | g=.6, β=.6·(.25,.5,.75,1) (interior optimum a*=β/g), σ=.5 | 2000 |
| S1-14 | high noise σ=2, g=.5, P_DEC→Q_INC: A β=.6, B β=.3; n∈{500,1000,2000,5000}; plus exact labels-to-certificate on a stream of length n | 5000 |
| S1-15 | J=8, q=(.02,…,.30), β alternating (.45,−.3), m∈{200,500,2000} | 2000 |
| S1-16 | allocators uniform / round-robin / adaptive (pilot 100/bin, batch 100, priority q*_j B_j/√(n_j+1), fresh bin-conditional draws, budget 5000): S1-14A, S1-09, NULLB(P_DEC→Q_INC) | 2000 |
| S1-17 | anytime (checked at every n ≤ 5000): NULLB U4; heterogeneous null | 5000 paths |
| S1-18 | ALT, J∈{2,4,8,16} | 2000 |
| S1-19 | G≡0; G≡.001 with β=0 | 2000 |
| S1-20 | J=8 NULLB: SABER vs naive unadjusted α per (bin, scale) | 2000 |
Screening = 500 reps/design; smoke = 100.

## Verdicts (analysis.py, exact one-sided 95% CP)
FC limit = α+δ+.01 = .06; CS limit α+.01; mass limit δ+.01.
S1-01: FC ≤ .06 for every design. S1-02: FC and simultaneous-CS coverage. S1-03: FC (null), CS coverage, SABER power ≥ S_pointwise at n=2000.
S1-04: FC in the null tilt designs. S1-05/06: stress, REPORTED (no guarantee claimed). S1-07: a_4=0 always, FC.
S1-08: mass coverage + FC. S1-09: power ≥ .80 at n=2000 + FC. S1-10: P(harmful bin selected) CP upper ≤ α+.01 + FC.
S1-11: REPORTED (powers). S1-12: FC in the σ=3 nulls. S1-13: coverage at the selected scale. S1-14: for BOTH A and B at
n=2000, power gain ≥ 20 pp OR median labels-to-certificate cut by ≥ 30% vs S_pointwise. S1-15: no LCB > truth on the covered
event. S1-16: adaptive FC on the null. S1-17: anytime FC ≤ .06. S1-18: CS coverage at every J. S1-19: 0 certificates. S1-20: SABER CS
coverage + FC (the naive arm is reported).
**W2 gate:** FC holds in all nulls; mass and CS coverage hold in all designs; power ≥ 80% in ≥ 3 of 4 moderate alternatives at n=2000
(S1-03 ratio17_alt, S1-09 onebin, S1-10 mixed, S1-18 J4); S1-14 PASS; no false certificate in S1-07; no failed unit.

## Amendment W2-A1 (before any screening result was read; 2026-12-15)
The first screening start was stopped at 3% because S1-16 was too slow; its rows are kept in raw/screening_aborted_speedfix/ and were not read.
For the uniform/rr allocators the label sequence does not depend on the data. Their certified status at each batch end is now read from the exact
status vector (`cert_time(..., return_status=True)`; identity l_j>0 ⇔ E(κ)≥1/α, checked against certify() on 540 cases with 0
disagreements). The adaptive allocator still inverts at every batch. Nothing else changes. Re-locked.

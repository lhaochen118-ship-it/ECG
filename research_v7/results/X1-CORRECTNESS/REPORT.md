# X1-CORRECTNESS — full result (locked protocol; GATE_X1 = PASS, 11/11 PASS)

| Test | Verdict | Evidence |
|---|---|---|
| X1-01 LP over W_Γ == Γ-expectile (Theorem X1) | PASS | 2000 random instances, 0 fail, max rel err 1.1e-14 |
| X1-02 Γ=1 bit-identical to V6 mean CS | PASS | 1000/1000 |
| X1-03 log-e monotone in θ | PASS | 11000 checks, 0 fail |
| X1-04 anytime coverage of Γ-expectile | PASS | every (family, Γ) cell ≤ 14/2000 misses (max .007, CP upper < .035); α = .025 → conservative |
| X1-05 Grüss dominance μ−κ ≤ e_Γ ≤ μ | PASS | 10000 checks, 0 fail |
| X1-06 certify_x(Γ=1) == V6 certify(L_w=0) | PASS | 1000/1000 |
| X1-07 LCB non-increasing in Γ | PASS | 1000/1000 |
| X1-08 CMM simultaneous coverage (K=4, Bonferroni) | PASS | 0/2000 misses (CP upper .0015); harmful selections 0 |
| X1-09 control-variate LCB coverage | PASS | 1/2000 (CP upper .0024) |
| X1-10 PrPl-EB anytime coverage | PASS | 2/2000 (CP upper .0031) |
| X1-11 budget refusal / α allocation | PASS | 200/200 |

X1-04 cells (misses / 2000): beta 4,5,8; skew 6,14,9; sym 3,7,5; unif 6,7,8 for Γ = 1, 1.5, 3.
Interpretation: the expectile e-process is valid and conservative (empirical miss ≤ .007 vs nominal .025), as expected
for a betting CS evaluated at 6 checkpoints. Raw: `raw/full/X1-CORRECTNESS.jsonl`; summary `summary_full.json`.

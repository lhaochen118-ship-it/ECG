# A1-PARTICIPANT-CS — protocol (S0+S1, locked before S1)
Theory: THEORY.md (P1 P-ep grid/aGRAPA, P2 EB-CS, P3 Catoni on U(c)=S−cN with known E[N²] envelope, P4 joint ratio CS;
cluster-mean aGRAPA = ΔC baseline, not a ΔP method). Code sim_a1.py; tests research_v3/tests/test_a1.py (4 pass).
Designs (constants): balanced N=10 (Nmax 10); reversal N∈{5,100} (Nmax 100); lognormal(log10, 1) discretised on 1..200
(Nmax 200); Zipf k^−1.5 on 1..100 (Nmax 100); geometric mean 10, unbounded (no cap → P1/P2 not applicable; P3/P4 use
exact E[N²]); negative control Pareto tail index 1.5 (E N² = ∞; P1/P2 with wrong cap 200 + clipping; P3/P4 with wrong
envelope E[min(N,200)²]). Row gains ±1 (L=1), two-type informative size: θ = θ_small for N ≤ median, θ_large set so
that ΔP hits its target. Hypotheses: nullP (ΔP=0, θ_small=.3), reversal (ΔP=−.05, θ_small=.3: ΔC>0), alt (ΔP=+.1,
θ_small=.3), equal (θ=.1 for all sizes); balanced has nullP and alt only.
Tests: one-sided H0: ΔP ≤ 0 at α=.05, monitored every group up to G; mirror test H0: ΔP ≥ 0 for sign recovery.
CS: two-sided running-intersection, α/2 per side, inverted on c ∈ [−1,1] step .01 (P4: ratio interval, α/4 per bound).
S1: G checkpoints 50 and 100 (one path to 100); 300 reps per null cell (nullP, reversal), 200 per alternative.
Seeds 97,000,000+1000·design+10·hyp+1. Metrics: rejection rate (Wilson 95%), median stopping group, CS coverage of the
true ΔP at G, mean CS width at G, sign recovery (mirror-test rejections in reversal).
S1 screen gate for a candidate (P2, P3, P4) — decides which ≤ 2 methods go to S2:
(a) validity: every non-negative-control null cell (nullP, reversal; 9 cells) has Wilson 95% UPPER bound ≤ .05
    — note: with 300 reps, 0/300 → upper .0126, 4/300 → .0337, 9/300 → .0565 (fail);
(b) coverage at G=100 not below P1-grid coverage by more than 2 pp in any cell;
(c) gain vs the better of P1-grid and P1-aGRAPA in at least one alternative cell at G=100 (or G=50 for designs
    without a cap: compared with nothing, reported as absolute power): power +10 pp, or CS width −20% at equal or
    better coverage. Designs without a cap count only for the validity arm.
S1 verdict: PASS (go to S2 with the top-2 by mean power gain over alt/equal cells) / FAIL (no candidate passes (a)–(c)).
Final A1 gate (V3 plan) is applied at S2/S3: Wilson upper ≤ .05 in all nulls (2,000 reps; 10,000 for the 2 hardest),
correct sign in reversal, +10 pp power at G=100/200 or −20% width without coverage loss.
Negative-control cells are reported, never used to pass or fail. Alpha: each listed test separately at .05; no
cross-method family claim. Compute: local 4 vCPU, ~5 min.

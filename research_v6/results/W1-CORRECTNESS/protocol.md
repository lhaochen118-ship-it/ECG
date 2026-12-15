# W1-CORRECTNESS — protocol (V6.0 SABER, A0-01..A0-20)

Locked before running the screening/full levels. The smoke run was a code check (a round-off bug in betting_cs was fixed after it:
when D = −B exactly, z = −1 − 1e-6 at θ = −B+ε. The fix clips D into [−B,B] after the |excess| ≤ 1e-10 check. The pre-fix smoke rows are kept in
raw/smoke_prefix_roundoff/).

Code: `research_v6/experiments/w1_correctness.py`. Sizes = registry (smoke/screening/full), seed `make_rng(61_000_000,'SABER',test,chunk)`.

| Test | Check | Verdict rule (pre-registered) |
|---|---|---|
| A0-01 | Hash of F and predictions of F on every row are unchanged after build + certify + predict + target_eval | 0 changes |
| A0-02 | The fit_path API has no X_V/y_V/X_T/y_T; the plan (G, caps, gate, bins, Huber δ) is identical when V/T labels change completely; plan changes when S changes (sensitivity, reported) | 0 differences |
| A0-03 | Mutating y_V (permutation + N(0,1) noise) leaves G(X), caps, bins and plan hash unchanged; CS L is allowed to change (reported) | 0 differences |
| A0-04 | Mutating y_T (N(0,100)) leaves plan, state, a, LCB and predictions on T unchanged | 0 differences |
| A0-05 | Over random (y,F,G,a,M,δ): \|D\| ≤ δ·a·M | 0 violations |
| A0-06 | Grüss: discrete within-bin laws (K=8), ratio w with b/a ≤ e^{L_w h}, m∈[−B,B]; half are adversarial (two-level w, m aligned with w): \|μ_T−μ_S\| ≤ κ | 0 violations |
| A0-07 | L_w=0 ⇒ κ=0, and μ_T=μ_S exactly in the synthetic generator with c=0 | 0 violations |
| A0-08 | Z ≥ −1 for random/boundary (D,θ) | 0 violations |
| A0-09 | Anytime false crossing at the true mean (α=.025, n=2000) for 3 bounded laws (±1 symmetric; skewed two-point; uniform[−1,.6]) | CP upper ≤ α+.01 for each law |
| A0-10 | log E(θ) is non-increasing on a 12-point θ grid | 0 violations (tol 1e-9) |
| A0-11 | Strong alternative (mean .5B, n=200): L finite, in (0,B], E(L) ≥ 1/α, fast ≤ reference, reference−fast ≤ 4B·2^-40 | 0 violations |
| A0-12 | Simultaneous coverage of every (bin, positive scale): J=2,K=2 at smoke; J=4,K=4 (n_V=1000) otherwise | CP upper of miss rate ≤ α+.01 |
| A0-13 | CP edges: lo=0 iff k=0, hi=1 iff k=n, k/n inside | 0 violations |
| A0-14 | Target-mass coverage J=4, m=500, q=(.05,.15,.3,.5) | CP upper of miss rate ≤ δ+.01 |
| A0-15 | Q is non-empty (Σlo ≤ 1 ≤ Σhi) and contains q̂ (J=2..16) | 0 violations |
| A0-16 | Greedy LP = vertex enumeration (1e-9) = scipy HiGHS (1e-7), J=2..5 | 0 violations |
| A0-17 | J=2, K=4 positive scales: the CS at the SELECTED scale covers μ_S(a*) | CP upper of miss rate ≤ α+.01 |
| A0-18 | Inactive bins: a_j=0 and the deployed predictor equals F bit-for-bit | 0 violations |
| A0-19 | apply_local_patch equals the certificate-side expression bit-for-bit | 0 violations |
| A0-20 | check_budget rejects α+δ+δ_w > .05; Σ allocated α ≤ α | 0 violations |

W1 gate: all 20 PASS and no failed unit. STOP rule (spec §11): any violation of Z≥−1 (A0-08), α accounting (A0-20), the support gate (A0-18) or predictor
equality (A0-19) stops the method immediately.

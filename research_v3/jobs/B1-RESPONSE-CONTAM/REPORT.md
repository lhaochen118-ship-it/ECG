# B1-RESPONSE-CONTAM — report (S1)
**Verdict: PASS for R2 (Huber M1-ms) only; R0 (MSE M1-ms) is not response-robust.** Protocol locked, raw
raw/b1_{0,1}.jsonl (576 fits = 96 data units × 6 arms, 0 failures, 0 divergences), tables B1_TABLES.md, verdict.json.
Kaggle CPU e14 × 2 kernels (≈14 and 24 min). Separation verified in S0 tests (Y-only keeps X bit-identical, X-only
keeps y bit-identical).
- Y-only: R2 beats the strongest baseline in 2/4 regimes with paired 95% CI < 1 — η 1% d 50: geo-mean MSE ratio .24
  (.16–.37) vs LGB; η 5% d 20: .17 (.14–.20) vs LGB; the other two .61 (.36–1.04) and .48 (.20–1.20). R0 wins 0/4 and
  is worse than the best baseline (1.21–1.89).
- Clean: R2/R0 MSE .98 (no robustness cost). X-only: no wins (R0 ≈ R2; ratios .47–1.10 with wide CIs). Joint: R2 wins
  1/4 (η 5% d 20 .45, CI .28–.72). t3: no wins.
- Capture of the true 2-dim subspace: R2 .90, R0 .72, RMAVE .74, SMAVE .49, MLP-OPG .49.
- Fit time (median, 1 thread): R2 36 s, R0 28 s, RMAVE 2.8 s, SMAVE 4.0 s, LGB .3 s.
- Interpretation: the V2 joint-contamination signal of M1-ms belongs to the loss, not the architecture: MSE M1-ms does
  not resist Y-outliers, the Huber head does. Huber regression is prior art, and every baseline here uses a squared
  loss — the arm list has no robust-loss baseline (e.g. LightGBM-Huber, robust MAVE). Novelty: none; any claim is
  "Huber-loss multi-index network is robust to response outliers vs non-robust SDR baselines", engineering only.
- Next permitted: B3-SEMISYNTH-REAL (with B2) — must add a robust-loss baseline (LightGBM Huber objective) to be fair.

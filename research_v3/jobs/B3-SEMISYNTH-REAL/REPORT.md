# B3-SEMISYNTH-REAL — REPORT (S1)
Verdict: **FAIL** (locked gate). 270/270 fits ROW, 0 divergences in any arm; Kaggle CPU (e15, 2 shards, 26–29 min).
- Win gate (R2 vs strongest baseline under Y-only 5%): **0/3**. abalone .929 (t-CI .846–1.021, not significant);
  california_housing 1.21 (1.135–1.291, R2 worse); wine_quality 1.046 (.992–1.104).
  The strongest baseline under contamination is LGB_HUBER on all three — the robust-loss baseline that B1 lacked.
- Clean degradation: geo-mean R2 / strongest clean baseline 1.165 (> 1.05): abalone 1.044, california 1.349, wine 1.122.
- What survives: Huber loss inside M1-ms is a real fix vs MSE M1-ms (R2/R0 under Y-only 5%: .72, .69, .78), and R2
  is the most stable SDR-family method. But the robustness comes from the loss (LGB_HUBER gets the same or more), and
  on real covariates M1-ms is not competitive with boosting even when clean.
- Consequence (plan): B4 is NOT opened; track B stops at S1 with a negative result. The B1/B2 claim stands only as
  "Huber loss repairs M1-ms", not as "M1-ms is a competitive robust regressor".
Tables: B3_TABLES.md; verdict.json; raw/.

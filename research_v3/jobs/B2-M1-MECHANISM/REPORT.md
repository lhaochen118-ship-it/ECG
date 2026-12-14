# B2-M1-MECHANISM — report
**Verdict: PASS — one mechanism: the Huber loss.** 200 fits (2 stress cells × n {512,1024} × d {20,50} × 5 seeds × 5
variants), 0 failures; Kaggle CPU e14+e15 (≈16 and 24 min). Tables B2_TABLES.md, verdict.json.
Mean log MSE ratio vs R0x (98.75% t-interval, Bonferroni over 4 factors):
| factor | Y-only η 5% | joint η 5% |
|---|---|---|
| HUBER loss | −1.50 (−2.01, −1.00) | −.72 (−1.12, −.31) |
| ONE_RESTART | −.25 (−.57, .07) | +.07 (−.18, .32) |
| RANK2_FIXED | −.25 (−.51, .01) | +.16 (−.16, .48) |
| NO_EARLY_STOP | +2.03 (1.30, 2.76) | −.04 (−.60, .52) |
- Only the loss has a same-sign effect in both cells (MSE ÷ 4.5 under Y-only, ÷ 2.0 under joint). Restarts and rank
  selection do not matter detectably; early stopping on the (contaminated) inner validation split is what keeps MSE
  M1-ms from collapsing under Y-only (without it, MSE × 7.6).
- Next permitted: B3 (B1 + B2 PASS).

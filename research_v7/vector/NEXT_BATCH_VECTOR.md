# VECTOR — next batch ideas (run together next time; none chosen on test data)
1. Population terms from an empirical-Bernstein / variance-adaptive bound on b and Q (t_b ~ sd(d) instead of range) —
   the range-based terms are what kill real-data power (W3 diagnosis). Expected to keep validity (T5 with EB).
2. Batch-mode primary with a separate, small population-shift test (two-stage: certify on V in batch, check M vs V covariate
   shift with a CS); the W3b batch arms deployed safely on bike (20/20, 0 harmful).
3. Declared/estimated sigma: replace worst-case sigma = .5 by a certified variance upper bound from S (VECTOR noise term
   scales linearly with sigma; declared-sigma batch doubled the bike gain .0033 -> .0059).
4. phi from F-quantile bins (piecewise-constant shift) instead of [1, d]: smaller R‖Ma‖ on real tasks.
5. ray2 / union geometry as real-data primary when the effective rank is 1 (bike has 1 dominant candidate).
6. M2 power (V2-06 .708 at n_V=500): select geometry with a data-split selector, or colopt (T8) as primary for r > 1.
7. W4: obtain >= 12 fresh task families (owner), or redefine W4 on time-split holdouts of the 2 untouched families + new
   OpenML regression tasks with a frozen manifest.
8. Ops: estimate unit cost from n (diamonds cost 6 was the slowest unit); shard W3 full on Kaggle only if > 20 min locally.

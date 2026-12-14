# B2-M1-MECHANISM — protocol (locked before run)
Question: which ingredient of M1-ms drives its behaviour under contamination? One factor at a time from R0x
(= M1-ms: 5 restarts, rank chosen from {1,2,4} by inner-validation loss, early stopping on the inner split, MSE loss):
ONE_RESTART (1 restart), RANK2_FIXED (rank fixed at the true 2), NO_EARLY_STOP (2,000 full-batch Adam steps, final
weights), HUBER (Huber loss for training and early stopping; δ = 1.345·MAD(y)). No full factorial.
Stress cells (bdata3): yonly η=5% and joint η=5%; n {512,1024} × d {20,50} × seeds 0–4 → 20 paired units per cell.
Metric: test MSE (clean test); per-unit log-ratio variant/R0x; capture; fit time.
Mechanism = a factor whose log-MSE effect has the same sign in both stress cells with the paired 95% t-interval
excluding 0 in both (Bonferroni over 4 factors: 98.75% intervals).
PASS: ≥ 1 mechanism identified. FAIL: none → stop track B mechanism work (per V3 plan).
Code `research_v3/jobs/B-CONTAM/sim_b3.py b2`, `mimx.py` (default equals mim.m1ms, tested). Cap: 2 Kaggle CPU kernels × 2 h.

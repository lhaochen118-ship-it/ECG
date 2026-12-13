# X1-D03R — dev report (13-12)

- Hypothesis: regression-only ARD memory with a gradient-based GP length-scale fit on 1,500 rows (M2) beats the
  isotropic KernelMemory (B0), closes the gap to LightGBM, at <= 3x B0 runtime.
- Protocol: protocol.md (locked; S0 smoke moneyball n=500). Code sim_x1.py, analyse_x1.py.
- Cases run: 4 screen-partition regression tasks (moneyball, bike_sharing_dc, diamonds, wind_ireland) x n {500, 5000}
  x 3 reps x 4 arms; 24 units, 0 failures, ~25 min on 4 workers. Confirm-partition data untouched.
- Results (X1_TABLES.md, 3-rep mean RMSE): M2 < B0 in 7/8 cells (only wind_ireland n=5000: 3.095 vs 3.080);
  M2 also beats LightGBM in every cell (e.g. bike 122.4 vs 137.3 at n=500; diamonds 632 vs 671 at n=5000; moneyball
  23.6 vs 26.5). Mean gap closed 376% (B0 > LGB cells only). Peak memory 1.08 GB.
  Runtime: M2 948 s vs B0 291 s total = 3.26x (limit 3x); at n=5000 the 1,500-row GP fit (100 Adam steps) dominates.
- **Verdict: FAIL** (runtime criterion only; accuracy criteria met).
- Descriptive (not a result to select on): the old M1 (sklearn GP, 400 rows) runs at 1.54x B0 and is < B0 in 6/8
  cells here; M2 vs M1 is 5/8 — the larger GP subsample buys little accuracy for 2x time.
- Next (owner decision; needs a new locked protocol): a cheaper M2 (e.g. 800 rows / 50 steps, budget fixed before
  running) or registering M1 for confirmation on the untouched confirm-partition regression tasks. Not run.

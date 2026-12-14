# B2-STRONG-SDR-BASELINES — S1 report (13-12)

- Hypothesis: the M1 family (R0 = M1-ms, or a B1 variant) beats strong SDR baselines (MAVE, RMAVE, SMAVE, MLP-OPG)
  and LightGBM in at least one non-trivial regime.
- Protocol: protocol.md (locked). Same 48 cells as B1 (B1-ROBUST-SMOKE/bdata.py); R0 rows reused from B1, baselines
  run by sim_b.py b2 (research_v2/lib/sdr.py, 20 unit tests). Local 4 workers (~8 min); the Kaggle CPU duplicate
  (ecg-v2-b2, e10) stayed queued and is not used.
- Cases run: 4 regimes x n {512, 1024} x d {20, 50} x 3 seeds x 5 baselines = 240 units; 0 failures/divergences.
- Results (B2_TABLES.md, geometric-mean test MSE; R0 vs best baseline, paired ratio with 95% CI):
  gauss R0 .127 vs RMAVE .118 (1.08, n.s.); t3 .158 vs RMAVE .196 (.80, n.s.); **contam .236 vs SMAVE .514 (.46,
  CI .27–.80)**; corr .120 vs RMAVE .137 (.87, n.s.). LightGBM is far behind everywhere (.49–.71). R0 capture .87–.97
  vs best baseline .65–.98.
- **Verdict: PASS** (gate: one non-trivial regime with a significant advantage — contamination).
- Consequence: Track B W2 (B3) still does NOT run — the blueprint runs W2 only when all W1 jobs of the track pass and
  B1 FAILED. What stands: M1-ms (unchanged) is markedly more robust to response contamination than MAVE-family SDR
  (a property of the restart/least-squares head fit, not of a new robust variant). Prior art: MAVE/RMAVE (Xia et al.
  2002), SMAVE; no novelty claim.

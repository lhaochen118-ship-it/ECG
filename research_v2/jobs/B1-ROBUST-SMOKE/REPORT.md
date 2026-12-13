# B1-ROBUST-SMOKE — S1 report (13-12)

- Hypothesis: a robustness change to M1-ms (R1 median/MAD scaling + clipping, R2 Huber loss, R3 robust
  whitening, R4 retraction + spectral control) improves test MSE under heavy tails / contamination / correlated
  nuisance without hurting the Gaussian case.
- Protocol: protocol.md (locked; S0 fix of R4 recorded). Code sim_b.py, bdata.py, analyse_b.py; batch-size fallback
  (research_v2/lib/bsfallback.py) active — every unit trained full batch (no OOM on CPU).
- Cases run: 4 regimes (gauss, t3, contam, corr) x n {512, 1024} x d {20, 50} x 3 seeds x 5 arms = 240 units,
  local 4 workers, ~30 min wall (1.07 CPU-h; median unit 15 s). Skipped: none. 0 failures, 0 divergences in every arm.
- Primary metric (paired geometric-mean MSE ratio vs R0, B1_TABLES.md):
  - R2 Huber: contam .71 (CI .55–.92) — the only stress regime passed; t3 1.08, corr .98, gauss .93.
  - R4: gauss .92, t3 1.09, contam 1.06, corr 1.04. R1: t3 1.41 (worse). R3: worse everywhere (whitening costs).
- Gate needs <= .90 in >= 2 of 3 stress regimes and <= 1.05 in gauss: no variant passes.
  **Verdict: FAIL** -> B3/B4 pruned (blueprint: B1/B2 fail prunes only B3/B4). B2 (R0 vs strong SDR baselines) is
  independent and still runs.
- What stands: R0 (M1-ms) is already stable (0 divergences, capture .87–.97); Huber loss is a targeted fix for
  response contamination only (−29% MSE), not a general robust successor. Prior art: robust SDR via Huber-type
  losses / Kapla–Fertl–Bura 2022 — no novelty claim.
- Raw raw/b1.jsonl, log run_b1.log. A Kaggle CPU duplicate (ecg-v2-b1, e08) was pushed for wall-time measurement
  only; the local run is the result.

# D4-ARD-FRESH-DEV — REPORT (S1)
Verdict: **FAIL** (locked gate; (1), (2), (3) and (5-LGB) fail). 40/40 units ROW; Kaggle CPU e14, 2 shards, ~34 min.
- (1) M2 < B0 in 3/8 cells (need ≥ 6). (2) mean log(M2/B0) −.007, CI (−.041, +.026): no overall gain.
- (3) per task, median M2/B0: house_prices_ames .837 (clear gain, d_prep 307), employee_salaries .999 (none),
  qsar_tid_11 1.080 (> 1.05: ARD hurts on 1,024 binary fingerprint bits at every n: 1.13, 1.07, 1.07).
- (4) pooled time M2/B0 1.22 — passes. (5) vs M1: time .11 (M1 timed out at 300 s in 27/40 units; on the 13 finished
  units M2/M1 log −.012) — passes; vs LGB: log +.073 (.032, .115) — M2 is less accurate AND slower → fails.
- Reading: the D1/D2 ARD gain (−.14 log on the screen tasks) does not transfer to fresh tasks. It appears where a few
  of many dense features matter (ames), is neutral with one-hot categoricals (employee) and is harmful on high-d
  sparse binary inputs (qsar), where length-scale fitting on 800 rows / 50 steps overfits. LGB beats B0 by −.080 log.
- Consequence (plan): D5 needs D2 AND D3/D4 signal → D5 not opened; D6 needs D4 PASS → D6 pruned regardless of D3b.
  D3b (EGC integration, harmful-null) still runs and is reported as its own result.
Tables: D4_TABLES.md; verdict.json; raw/. RSS peak 4.6 GB (qsar n=4594).

# D1-ARD-REPRO — report
**Verdict: PASS.** Cases: X1b 24 units (4 screen tasks × n {500,5000} × reps 0–2 × B0/M1/M2/LGB), local 4 vCPU,
same environment lock. 0 failures. Raw `raw/d1_0.jsonl`, analysis `analyse_d1.py`, `verdict.json`.
- Reproduction: 96/96 unit×arm losses bit-identical to X1b raw (max relative deviation 0).
- Gate counts reproduce: M2 < B0 8/8 cells, M2 < M1 3/8, M2 < LGB 6/8.
- Effect: mean log(RMSE M2/B0) = −.142 (paired bootstrap 95% CI −.177 to −.107) over 24 units (≈ −13% RMSE;
  units are not independent across n, see R0-REPO-AUDIT finding 3).
- Runtime: pooled M2/B0 = .97 (X1b reported 1.10 with import time inside timings; D1 warms up untimed); per unit
  median ratio 12.6× at n=500 (1.3 s vs .1 s) and .90× at n≈5000. M2/M1 pooled time .66. Peak RSS 1.62 GB (< 2 GB).
- Compute: ~12 min wall locally (shared with other jobs). Next permitted: D2 result decides D3/D4/D5.

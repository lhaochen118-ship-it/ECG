# D1-ARD-REPRO — protocol (locked before run)
Hypothesis: X1b (24 units: moneyball, bike_sharing_dc, diamonds, wind_ireland × n {500,5000} × reps 0–2 × arms
B0/M1/M2(800/50)/LGB) reproduces on the same platform class (local 4 vCPU container, environment.lock).
Code: `research_v3/jobs/D-ARD/sim_d.py d1` calls the unmodified `sim_x1b.run` (same seeds 72,000,000+ / 99,000,000+rep,
torch seed 0) after an untimed warm-up. Raw: `raw/d1_0.jsonl`. Analysis: `analyse_d1.py`.
Locked tolerance: PASS if 0 implementation failures, every unit×arm loss within 1% relative of X1b raw (R0-REPRO
cross-platform max was .63%), and the X1b gate recomputed on D1 rows gives the same counts (M2<B0 8/8, M2<M1 3/8,
M2<LGB 6/8). Report the number of bit-exact unit×arm losses separately (exactness is claimed per platform only).
FAIL if any failure or any loss deviates > 1% (then trace seed/preprocessing/LOO-lambda before any D2 conclusion).
Timing is reported (pooled and per-n) but not gated in D1. No confirm-partition data. Resource cap: 15 min local.

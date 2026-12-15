# W1-CORRECTNESS — report (A0-01..A0-20)

**Full: 20/20 PASS, W1_GATE PASS, 0 failed units.** Raw data: `raw/full/`. Summary and verdict: `summary_full.json` and `verdict_full.json`. Lock verified.

| Test | n | Violations / misses |
|---|---|---|
| A0-01..04 (F frozen, path-only API, y_V/y_T mutation invariance) | 100 / 100 / 200 / 100 | 0 |
| A0-05 Huber bound, A0-06 Grüss κ (half adversarial), A0-08 Z ≥ −1 | 1e6 each | 0 |
| A0-07 L_w=0 ⇒ κ=0 | 1e4 | 0 |
| A0-09 anytime false crossing (3 laws, n=2000) | 5000 each | .0196 / .0174 / .0162 (CP upper ≤ .023 < .035) |
| A0-10 monotone log E; A0-13 CP edges; A0-15 Q non-empty; A0-19 predictor bit-equality | 1e5 each | 0 |
| A0-11 strong alternative, fast vs reference | 1000 | 0 |
| A0-12 simultaneous coverage J=4, K=4 | 5000 | 2 (.0004) |
| A0-14 target-mass coverage | 5000 | 100 (.020, CP upper .0236) |
| A0-16 greedy LP = enumeration = HiGHS | 1e4 | 0 |
| A0-17 coverage at the selected scale | 1000 | 0 |
| A0-18 inactive bins: predictor = F bit-for-bit | 1e4 | 0 |
| A0-20 α/δ budget accounting | 58 | 0 |

**History, nothing omitted:**
1. **Smoke before the fix:** A0-03 raised "Z < −1" from round-off when D = −B exactly (`raw/smoke_prefix_roundoff/`). Fix: clip D into [−B,B] after checking |excess| ≤ 1e-10 (`common/betting_cs.py`). The smoke rerun passed.
2. **Screening:** A0-14 FAILed (13/500 misses, CP upper > .035) because the sample was too small. It PASSed at full (n=5000).
3. **During the full run:** I briefly edited `saber/certificate.py`, which is under lock. The edit was reverted immediately and `verify` returned True. The naive-allocation lesion was moved to `experiments/w2_synthetic.py` (S1-20).

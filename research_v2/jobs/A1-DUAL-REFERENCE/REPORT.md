# A1-DUAL-REFERENCE — S1 report (13-12)
- Hypothesis: an incumbent-only certificate (D10) can be valid for SAFE_REPAIR yet be misread as feature evidence;
  a dual reference (incumbent + no-feature anchor) separates the two labels without losing useful power.
- Protocol: protocol.md (locked ad92d4d; S0 calibration of the positive control recorded there). Code sim_a1.py.
- Cases run: 4 scenarios x G {30, 60} x sizes {bal, 1:10}, 300 reps, arms A–E. Skipped: none (learners deterministic,
  so the 3-seed rule does not apply).
- Primary results (A1_TABLES.md): S1 (X-null, overfit incumbent), G = 60: incumbent-only promotes 272/300 (bal) and
  240/300 (1:10) — correctly, the candidate repairs the overfit incumbent (true gain +.28) — but in 176/300 and
  137/300 reps the candidate's true gain vs the no-feature anchor is <= 0: "misread" rate .59/.46 (Wilson lower
  .53/.40). Dual reference: 0 false FEATURE_SIGNAL in every null/shift cell (B and C); positive control S3 G = 60 FS
  power .94 (bal) / .85 (1:10); joint promotion only .18 because SR vs a partially good incumbent is weak at G = 60.
  S2/S4: no arm promotes. E (row-level naive) produced no false labels here (effects far from 0) — not informative.
- Verdict: **PASS** (semantic gap real; dual reference controls FS; FS power kept).
- Compute: ~4 min, 1 core. Next permitted: A1 S2 (G 60/100/200, + 1:50, 2,000 null / 500 positive reps).

## S2 (13-12)
Cases: S1–S4 x G {60, 100, 200} x sizes {bal, 1to10, 1to50}; 2,000 reps (S1/S2), 500 (S3/S4) (sim_a1.py s2,
4 workers, ~35 min). Raw raw/s2.jsonl, A1_S2_TABLES.md, verdict_s2.json.
- S1 (X-null, overfit incumbent; candidate = anchor quality, +.29 vs incumbent): incumbent-only test (A) promotes
  .72–1.00 and so "misreads" a SAFE_REPAIR as a gain .37–.57 of the time; the dual reference (B) gives 0 false
  FEATURE_SIGNAL and 0 false SAFE_REPAIR in all 9 cells; anchor-only (C) and E also 0.
- New S2 finding: the single-test convex reference D (0.5 x incumbent + 0.5 x anchor) also misreads: false "beats
  anchor" .011–.022 at G = 100 and .41–.54 at G = 200 (power to beat the mixture grows with G while the gain over
  the anchor is 0). A mixed reference is therefore not a substitute for two separate tests.
- S2 (no gain): 0 promotions for every method. S3 (real feature signal, +.55 vs anchor): B FS power .80–.97 at
  G = 60, 1.00 at G >= 100. S4 (harmful): 0 promotions.
**S2 verdict: PASS** (B calibrated in all cells and FS power >= .8). Prior art: dual-reference testing is WSR
dKelly / Choe–Ramdas style comparison — benchmark, not novelty. Never report a SAFE_REPAIR as FEATURE_SIGNAL.

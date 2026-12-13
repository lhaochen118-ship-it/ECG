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

# ECG / EGC — Repository Audit Summary V3.0
Date: 2026-12-14

Repository: https://github.com/lhaochen118-ship-it/ECG
Active branch: `claude/determined-noether-885alh`
Audited HEAD: `81e58fa25afe404449d16703731689fa3911e628`
Previous V2.1 audit: `20a19881bab30b8be8dd1ee34b828eeaa3fcde0d`

## Inspected
`CLAUDE.md`, `docs/HANDOFF.md`, `docs/DIRECTION_B_STRONGER_MEMORY.md`, research_v1 handoff/state, D03-S protocol/report/tables/source, G0-D manifest and tasks loader, research_v2 state/blueprint, all A/B/C/X reports/verdicts/tables, and research_v2 core libraries.

## Current evidence
- R0-REPRO PASS: D10 4,000/4,000 bit-identical; D04 Kaggle 640/640 exact.
- A1 PASS: dual reference prevents false FEATURE_SIGNAL in tested X-null designs; direct known tests.
- A2 PASS: both estimands calibrated; participant test low-power due Nmax scaling.
- A3 PASS: aGRAPA power +32.4 pp at G=100 in S3; known prior art.
- A4 PASS but null designs uninformative; naive negative control also had zero false promotions.
- A5 INCONCLUSIVE: 0/80 xnull FS; only 1/4 real tasks met practical-effect gate.
- A5b FAIL: anchor-quantile clipping changed estimand; 40/80 xnull false FS.
- B1 FAIL broad robust variants; B2 PASS M1/SMAVE ratio .46 (CI .27-.80) in joint contamination, only 12 paired cells.
- C1/C2 PASS; D10 fails under dependence, corrections are known-envelope/direct prior art.
- C3 FAIL: route2 calibrated 4 temporal tasks but beat block baseline only 1/4.
- X1b PASS: M2 beats B0 8/8, mean RMSE -13.1%, runtime 1.10x, only 4 tasks x 2 n x 3 reps; no confirmation.
- X2, X3/X3b FAIL.

## Critical methodological corrections
1. Use Wilson 95% upper bound <=.05 for calibration.
2. X1b is a screen, not confirmation.
3. Old B1 changed both X and Y; it did not isolate response robustness.
4. A5b clipping changed the estimand.
5. Check actual prior usage before calling any `partition=confirm` dataset untouched.
6. Keep cluster-average and participant-average estimands separate.
7. Do not restart the old `ops/kq.py` loop or change production defaults.

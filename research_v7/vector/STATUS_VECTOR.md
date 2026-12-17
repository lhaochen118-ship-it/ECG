# VECTOR (V7.0 package) — STATUS 2026-12-16

Branch `claude/amazing-fermi-6xlnop` (no PR). Everything lives under `research_v7/vector/`; production code, ecl/, V1–V6, V7
SABER-X/CMM locks and results are untouched (C0-01 guard).

## Verdict per wave (registered tests: 68)
| wave | tests | PASS | NEG | report-only | not run | gate |
|---|---|---|---|---|---|---|
| W0 audit (C0-01..06) | 6 | 6 | 0 | 0 | 0 | PASS |
| W1 correctness (A0-01..26; + A0-26b, REF extra checks) | 26 (+2) | 26 (+2) | 0 | 0 | 0 | PASS 28/28 at smoke, screening, full |
| W2 synthetic matrix (V2-01..23) | 23 | 20 | 1 (V2-06) | 2 (V2-12/13) | 0 | GATE_W2 PASS (G1–G4, 0 red flags) |
| W3 real/semi replay (R3-01..08) | 8 | 4 (R3-01/02/04/08) | 2 (R3-03, R3-05) | 2 (R3-06/07) | 0 | GATE_W3 FAIL |
| W4 confirmatory (C4-01..05) | 5 | — | — | — | 5 | not run: W3 failed AND only 2 fresh families (needs >= 12) |
| **total** | **68** | **56** | **3** | **4** | **5** | |

## What is established (positive)
- Certificate validity: null harmful-deploy rate CP upper <= .0076 in every W2 null cell; S1/S2 harmful 0; E2E harmful 0;
  W3 real data 0 harmful deployments over 100 real units x all arms; semi-synthetic null_shift harmful 4/1500 (CP .0068 < .05).
- Power on structured shifts (W2 full, n_V = 500): M1 1.0, M2 .708, M3 .999, M4 .999, H1 .971 (SABER: M2 .089, M3 .038, M4 0).
  Label reduction vs SABER (G3): M1 .80, M2 .50, M3 .875, M4 .95. Semi-synthetic on real covariates: none 1.0, select .782,
  gap 1.0 (SABER .956/.11/0; wltt fails select/gap).
- T3* (Chernoff over lambda) numerically <= min(T3, HKZ) for k = 1..64 and 4 alpha levels (W0).
- Bit-identical screened_lower vs V6 lower_cs_batch (A0-26b, maxdiff 0). X3 CMM replay matched 100/100 (R3-08).

## What is negative (reported as run)
- V2-06: M2 power .708 < .8 at n_V = 500 (reaches .988 at n_V = 1000 in E2E).
- R3-03 (needs ≥ 5/8 task medians > 0; got 0/8): the PRIMARY (population mode, coord, R = 2||theta_S||, eps .02) deployed 0/100 real units; the whole R x eps grid
  (12 arms), vec_ball, vec_const_phi also 0 deployments. vec_batch deploys on bike_sharing only (median TE gain .0036/.0033
  vs scalar_V5 .0103, CMM .0103, oracle candidate .0103).
- R3-05: primary never beats unconditional retrain_HS (which is >= 0 median on 9/10 design-tasks).
- W3b variants (D-033 follow-up, registered before the full read): clipped-direction batch deploys 20/20 bike units, 0
  harmful (median .0032–.0036; with declared sigma .0059); range-scaled population variants 0 deployments everywhere.

## W5 next batch (2026-12-17; DEVELOPMENT, second use of dev tasks): `results/w5/FINDINGS.md`
| test | result |
|---|---|
| W5-01 T5-EB lemma coverage | PASS (0 misses / 16 000 draws) |
| W5-02 primary harm | PASS (0) |
| W5-03 primary utility | NEG (0 deployments) |
| W5-04 R3-03 replica | NEG (0/8) |
| W5-05 secondary harm | PASS (0 / 60 deployments) |
| W5-06 diagnostics | REPORTED |
| W5-07 reproduction | PASS (100/100 exact) |

Summary:
- GATE_W5_VALID PASS, GATE_W5_UTILITY FAIL. Over the 7 W5 tests: 4 PASS, 2 NEG, 1 REPORTED.
- Population arms are NEG even with EB constants (t_b 6–10× smaller). m_needed on bike ≈ 1.3–1.7·10⁵ unlabeled target
  rows vs 1296.
- Batch arms STRONG_POS on bike only (E3 and E3b, 10/10 deployments each, 0 harm). The bins φ gives the most:
  .0065–.0073 ≈ 65–70% of the best candidate.
- Warm-start finding: cvxpy re-used the Clarabel solver, so results depended on solve history at ~1e-7.
  - Fixed with `warm_start=False`.
  - W3 re-run with the final code: 0 decision changes (`results/w3/RECHECK_FINAL_CODE.md`).

## Post-hoc diagnostic (2026-12-17, not registered): `results/w3_diag/DIAG.md`
- Temporal (bike, wind): the population term 2t_b‖a‖₁ + t_Q‖a‖₁² is .33 (bike, m ≈ 1300) to .54 (wind, m ≈ 490). The best
  plug-in gain is only .0073–.0093 (bike) and .0006–.0009 (wind). All other penalties together are ≈ .006–.015.
- IID (6 tasks): the V-estimated gain is ≤ 0 for every candidate, so abstaining is the correct decision.

## Document map
- `ALL_TESTS_VECTOR.md`: all 68 tests with registry pass conditions and results.
- `HYPOTHESES_AND_REASONING_VECTOR.md`: hypotheses, decisions, incidents, environment.
- `PAPER_NOTES_VECTOR.md`: claims → theorems → code → evidence.
- `HANDOFF_VECTOR.md`: how to continue and reproduce.
- `NEXT_BATCH_VECTOR.md`: next experiments.
- `claims.json`: claims ledger.
- Chat archive: `docs/chat_archive/SESSION_2026-12-16_VECTOR*.md`.
- Session-wide index: `docs/SESSION_INDEX_V8.md`.

## D-033 classification
- VECTOR on synthetic / semi-synthetic structured shift: STRONG_POS.
- VECTOR population-mode on real tasks: **FAIL (utility)** — 0 deployments across the full sensitivity grid and two
  population variants; validity intact. Code review done (results/w3/REPORT_review.md + HANDOFF "code review"): no bug —
  same code path has power 1.0 on semi-synthetic real covariates, W1 28/28, X3 replay 100/100; batch mode (identical except
  the population terms) deploys, so the population terms dominate the attainable gain (~.01 on the [0,1] scale).
- VECTOR batch mode on real tasks: MILD_NEG (valid, deploys only where the gain is large, ~1/3 of the best gain).

## Ops findings fixed this run
- core/optimizer.py: eps blocks with > 256 rows as constant data (cvxpy DPP Parameter cost O(m^2) memory: 10.5 GB on a
  diamonds unit -> 325 MB, 34 s -> 11 s); LCB difference <= 4.6e-12 on 32 paired problems; W3 diamonds unit decisions identical.
- experiments/run.py: ProcessPoolExecutor + BrokenProcessPool -> retry remaining units with half the workers (multiprocessing
  Pool hung forever after a cgroup OOM kill). All LOCK.json re-locked with `relock_note` + previous hashes.

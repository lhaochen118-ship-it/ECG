# RECLASSIFICATION_V7 — every non-PASS outcome V4–V7 re-graded with the D-033 ladder (2026-12-16)

Ladder (`OPS_RULES_V7.md`, chủ dự án 2026-12-16): **FAIL** only when a direction is *clearly very negative* (and then
a written code review); **MILD_NEG** → must try variants / another setup; MIXED / POS / STRONG_POS otherwise.
The original locked verdicts are NOT changed (they stay in each STATUS / verdict json). This file is an additional
reading, used to decide what gets more experiments. Evidence column points to the file with the numbers.

## V7 (this chat)
| Item | Original | D-033 grade | Evidence → action |
|---|---|---|---|
| P-X3 low IID power of CMM-betting (12/60 dev, 14/40 X4) | REPORTED | MILD_NEG → **fixed by X5: STRONG_POS** (tight clip / menu of clips: regime-A deploys 46 → 84–89 /120, harm 0–1) | `results/X5-VARIANTS/REPORT.md`; fresh confirmation X6-FRESH (see below) |
| E1 PrPl-EB weaker than betting | REPORTED | MILD_NEG (variant fh_eb also MILD_NEG: 24/120) | code reviewed, formula correct; cause B/sd 9–38; next: J-09 (EB on clipped menu) |
| E2 control variate weaker | REPORTED | MILD_NEG (cv_alloc 20, cv_beta.5 29 /120) | same cause + α split + range (1+β)B; next: J-09 |
| E3 probe 100 labels too weak | REPORTED | MIXED (probe 300/1000: 12/20 E3 deploys, 0 harm) | benchmark has no true regime-B shift → J-05/J-10 |
| Fixed-sequence / split-V selection (new in X5) | – | MILD_NEG (order wrong on temporal; split loses half of V) | fixseq_clip90 is STRONG_POS in aggregate but 10–12/20 on E3/E3b → J-08 data-driven order |
| X4 C2 holds only trivially on cpu_activity / grid_stability (0 deploys) | PASS (C2) | MIXED | clip menus deploy there 5–9/10 (2nd use); on fresh X6 tasks the same pattern holds (naval 0 → 8–10/10) |
| S1-06 concept drift .8 → FC 2000/2000 (all methods) | REPORTED | **IMPOSSIBLE (theorem N1)**, not a method failure | needs target labels: J-05, J-10 |
| S1-05 ratio oscillation beyond L_w | REPORTED | POS (0 FC; competing WLTT-grid 37 %) | – |
| X0-04 novelty | PARTIAL_PASS | MIXED | `results/X0-AUDIT/NOVELTY_MATRIX_V7.md` |
| X4 temporal confirmation | NOT_RUN | – (no untouched temporal data) | J-06 |
| X6-FRESH H6a/H6b/H6c (fresh tasks) | – | **CONFIRMED ×3** (menu_clips 28/40, clip90 25/40, fixseq_clip90 27/40 vs base 19/40; 0 harm) | `results/X6-FRESH/REPORT.md` |

## V6 (SABER V6.0)
| Item | Original | D-033 grade | Why |
|---|---|---|---|
| S1-19 no-residual negative control | FAIL (2/2000 certs with G ≡ .001) | **POS** | rate .001 ≤ α = .025; the locked rule "0 certificates" was stricter than the guarantee; V7 seeds 0/2000 (X2) |
| W2 gate (mass_coverage_all) | FAIL | MIXED | 3/49 designs over per-design threshold = multiplicity artefact (D-029); pooled miss .0211, CP upper .0218 < δ |
| W3 gate SABER-Grüss (0/8 positive tasks; NO_UPDATE 80/80) | FAIL | **FAIL kept** for the Grüss penalty (clearly very negative: 0 power) — code review = V7 X0/X1 (Grüss is valid but dominated, theorem X1) → **superseded by SABER-X** (E3b bike+wind 20/20 at L_w .25) | `research_v7/results/X3-DEV/REPORT.md` |
| S1-04 within-bin shift: SABER power 0 | PASS (validity) | MILD_NEG → fixed in V7 (SABER-X tilt power 1.000 / .989) | `results/X2-SYNTH/REPORT.md` |
| R3-05 certifies only at L_w = 0 | REPORTED | MILD_NEG → fixed in V7 (SABER-X certifies at L_w .25/.5) | X3 |
| A0-14 / S1-08 screening FAIL, full PASS | PASS | POS | n = 500 screening too small |
| W4 C4-01..04 | NOT_RUN | – | gate-blocked; V7 X4 + X6 play this role for CMM |

## V4–V5 (not re-run in this chat; graded for the next batch)
| Item | Original | D-033 grade | Suggested variant (NEXT_BATCH J-11) |
|---|---|---|---|
| V4 E1-NULL-CALIBRATION (perm any-step 33/400) | FAIL | FAIL kept (clearly negative) — root cause already found by code review: certified Huber loss while base/metric was MSE | fixed in V5 by loss alignment; no rerun needed |
| V4 E2-POSITIVE-CONTROLS (CRB ≈ base) | FAIL | MILD_NEG | CRB residual with tight clip + CMM menu (X5 lesson: B/sd) |
| V5 E2-04 PAIR XOR (25 % cert at n = 2000, 78 % at 5000) | FAIL | **MILD_NEG** (works at n = 5000) | larger n or clipped residual; XOR needs interaction features in the candidate |
| V5 E3b-01 gate (median 0, 3/8 tasks positive; 0 harm / 66 certs) | FAIL | MIXED (safety perfect, utility low) | V7 CMM + clip menu is this variant: E3b 20/20, captured .95 — but only on the 2 temporal tasks (bike, wind), not 8 |
| V1–V3 FAILs | – | not re-graded here | J-11: re-grade with the ladder |

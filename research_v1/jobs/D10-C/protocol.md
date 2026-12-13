# D10-C protocol — fresh confirmation of unit-level certification (LOCKED before any run)
Runbook §16 (Wave 3). Selected by the owner (2026-12-13) after D10-S PASS (screen). Claim under test (EXECUTION_PLAN
D10): type-I control for every dependence design for which a guarantee is claimed (independent units).

## Frozen method
**M1** = unit-disjoint S/V split + unit-level e-process, EGC defaults (baseline mode, α = 0.05), code of D10-S
(`sim_d10.py`, G0-B hooks) unchanged except the harness split fix of 2026-12-13 in `G0-B/sim.py`: the group split
never puts every unit in V. Root cause of the D10-S N05_1to50 failures (114/2000): when the dominant unit (72 % of
rows) was drawn last, S was empty → median of an empty y_S = NaN → `HuberLoss: delta must be positive`. This was a
test-harness bug, not an EGC/MAD bug (EGC already floors MAD = 0 by sd). Verified: the 3 previously failing reps run;
previously completed reps reproduce bit-identically.

## Designs (2,000 replications each unless stated; seeds 500,000,000+; outcome as D10-S: false consolidation =
consolidated AND true gain over the memory reference on fresh rows from new units ≤ 0)
Fresh synthetic (claimed class, independent units, never used before):
- C01_t3: random intercept ICC 0.3, heavy-tailed t3 noise; C02_zipf: 40 units with Zipf sizes; C03_rslope: unit
  random slopes with mean 0 plus intercept; C04_dup_imb: exact duplicates (1–3 copies) within units, sizes 1:10.
Real-structure semi-synthetic nulls (confirmation partition, never touched): R_medicare (Provider_Id), R_avocado
(region), R_mip (instance_id): real X (top-5 principal components of the NumericPrep matrix, unsupervised) and real
unit ids, ≤ 30 rows per unit, units sampled until ≥ 600 rows; y = √0.3·b_unit + √0.7·ε independent of X; fresh rows
from the remaining units (≥ 4,000 rows where available; avocado ≈ 1,000, mip ≈ 490).
Implementation alignment (D10-D part, reported separately): C05 = D10-S N05_1to50 rerun with the harness fix.
Descriptive (500 reps, not gated): Y_* = the same three real-structure draws with the real target.

## Comparators (same fits)
B0 row split + row e-process (current EGC), B1 unit split + row e-process, B2 cluster bootstrap.

## Gate
- **CONFIRMED:** for every null design (C01–C04, R_medicare, R_avocado, R_mip) the M1 false-consolidation Wilson 95 %
  **upper** bound ≤ 0.05 (stricter than the screen's lower-bound rule), implementation failures ≤ 1 % per design, and
  C05 has 0 failures with upper bound ≤ 0.05.
- **NOT CONFIRMED:** any null design with upper bound > 0.05 or > 1 % failures.
Power is not re-gated (known low; D10-S); consolidation rates on Y_* are reported.
Run locally (4 vCPU, fork pool, 1 BLAS thread); all methods of a replication share the same draw and process.

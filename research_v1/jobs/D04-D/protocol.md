# D04-D protocol — identifiability and sample efficiency of the multi-index learner (LOCKED before the run)

Runbook Wave-2 row D04-D: "identifiability/sample-efficiency analysis and strongest subspace baseline". Triggered by
D04-S PASS (G01 and G05 at n = 4,096). Code: `sim_d04d.py` (same commit), reusing the locked D04-S learners
(`jobs/D04-S/sim_d04.py`). Runs on one Kaggle RTX kernel (CPU, 1 thread per worker). Seeds 75,000,000 + …, 5 per cell
(new seeds; no D04-S data reused).

## Questions
Q1 (sample efficiency). How many samples does each method need to recover B (capture ≥ 0.9) and to reach a given
risk? D04-S showed M1 failing at n ≤ 1,024 on G05; is that an optimisation failure (fixable by restarts) or a
statistical one?
Q2 (identifiability). Does M1 recover the subspace in cases where the classical inverse-regression estimators are
known to fail, and where the subspace is identifiable only up to rotation?

## Generators (all regression, ε ~ N(0, 0.3²), fresh 10,000-row test set)
| ID | d | y | r | note |
|---|---|---|---|---|
| G01 | 100 | sin(2u1) + 0.5 u2² | 2 | D04-S rotated ridge |
| G05 | 200 | tanh(2u1) + u2u3, block-correlated nuisance | 3 | D04-S nuisance case |
| G06 | 100 | u1² + u2² (radially symmetric) | 2 | SIR has no signal (E[x|y] = 0); B identifiable only up to rotation (capture is rotation-invariant) |
| G07 | 500 | sin(2u1) + 0.5 u2² | 2 | higher ambient dimension |
n ∈ {512, 1,024, 2,048, 4,096, 8,192}.

## Methods (subspace estimators use the true rank r; predictive arms as in D04-S)
- **M1**: D04-S M1 unchanged (rank chosen from {1, 2, 4} by inner validation, single start).
- **M1-ms**: M1 with 5 random orthonormal starts per rank, best inner-validation loss (tests Q1: optimisation vs
  statistics). Mechanism-specific addition; reported separately from M1.
- **M1-oracleB**: M1's head trained on the true B (fixed), the risk floor for this model class.
- **B3 RFM** (D04-S), **B1 LightGBM** (D04-S), **B2 MLP** (D04-S).
- Subspace baselines: **SIR** (10 slices), **SAVE** (10 slices), **MLP-OPG** (top-r eigenvectors of the average
  gradient outer product of the fitted B2 MLP). Each is also given a nonlinear head (the M1 MLP head trained on the
  estimated r-dimensional projection) so that its risk is comparable.

## Metrics
Capture (‖P̂B‖²_F / r) and test MSE per unit; n90 = the smallest n on the grid at which the mean capture over seeds is
≥ 0.9 (∞ if never); risk curves; seed stability (sd of capture).

## Gate (D04-D)
- **PASS:** (a) M1 or M1-ms has n90 ≤ the best subspace baseline (RFM, SIR, SAVE, MLP-OPG) on at least 3 of the
  4 generators, **and** (b) on G01 and G05 at n ≥ 4,096, M1 or M1-ms has lower mean risk than every non-oracle
  baseline, with a 95 % t-interval (5 seeds) excluding 0 for the best comparator.
- **FAIL:** a subspace baseline (with head) matches or beats M1/M1-ms on both risk and n90 on ≥ 3 generators.
- Otherwise **INCONCLUSIVE**. Q2 on G06 is reported as an identifiability check (SIR expected to fail).

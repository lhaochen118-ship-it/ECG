# VECTOR W1 protocol (A0-01..A0-26 + A0-26b + REF)
Implementation: `core/` (contrast, noise_ball, weights, certificate, optimizer), `baselines/comparators.py`.
Tests: `experiments/w1_correctness.py` (one unit per test). Deterministic tests run every specified case;
stochastic tests (A0-07, A0-12, A0-15, A0-25, A0-26) use REPS = smoke 100 / screening 500 / full 2000 independent
replicates (seed = SHA-256 of (W1, test, case, rep)) and gate on the exact two-sided 95% Clopper–Pearson bound:
failure/false-certification CP upper <= .06 (= alpha + .01); coverage CP lower >= .94 (A0-12).
A0-26b: screened betting LCB (comparators) == frozen V6 lower_cs_batch on every decision-relevant output.
REF: the package's 20 reference tests pass and our lcb equals the reference lcb (|diff| <= 1e-12, 100 instances).
GATE_W1 = every unit n_fail == 0 and no error at level full. Pre-lock fixes found by the smoke run (recorded):
(1) `project_capped_simplex` lost feasibility for huge finite inputs (1e300) — fixed by shift-invariant projection;
(2) REF checker used -I (breaks the package's relative import) — fixed to -s -E with cwd.

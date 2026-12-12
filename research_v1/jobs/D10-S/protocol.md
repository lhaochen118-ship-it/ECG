# D10-S protocol (LOCKED before the full run)
Hypothesis H-D10: unit-level certification controls type-I error under independent-cluster sampling.
Code: `sim_d10.py` (this commit); theorem: `theorem.md`.
- Null cases N01–N07 (see sim docstring), 2,000 replications each, real EGC pipeline, outcome = false
  consolidation as in G0-B (true gain on ≥ 4,000 fresh rows from new units ≤ 0).
- Methods: B0 row split + row e-process; B1 unit split + row e-process; M1 unit split + unit e-process;
  B2 cluster bootstrap; C1 row bootstrap (negative control). B3 not run (no theorem).
- Statistic-level power/counterexample: δ ∈ {0, .1, .2, .5} × G ∈ {20, 50, 100, 200}, 2,000 reps.
- Claimed designs for M1: N01–N05 (independent units). Not claimed: N06 (between-unit dependence).
- **PASS** (runbook): for every claimed design, Wilson 95 % lower bound of the false-consolidation rate ≤ 0.05 for
  M1, and the statistic-level δ = 0 rejection rate of M1 compatible with ≤ 0.05; power characterised (reported).
- **FAIL**: any claimed design with Wilson lower bound > 0.05, or proof/implementation mismatch.
- Seeds: null 200,000,000+, 300,000,000+ (N07); power 400,000,000+; smoke 8,000,000+.

## Amendment (before any null result was read; e10 v1 crashed after 72 units)
EGC raised `HuberLoss: delta must be positive` (MAD of the S targets = 0) in one unit, stopping the pool. Units now
record exceptions as IMPLEMENTATION_FAILURE rows. False-consolidation rates are computed over completed units, and the
number of failures per case is reported next to them. A case with > 1 % failures is reported as
partially failed and cannot support a PASS by itself.

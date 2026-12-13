# Wave 3 — confirmation report (runbook §16–17)
Owner selected D04 and D10 (state/DECISIONS.md D-020, 2026-12-13). Both protocols were locked at 00a08e8 before any
run. Each used a frozen method, fresh mechanisms/designs and the confirmation partition, with no selection after the
start.

| Direction | Frozen method | Verdict | Evidence | Report |
|---|---|---|---|---|
| D04-C | M1-ms (learned projection + MLP head, 5 restarts) | **CONFIRMED** (synthetic claim) | 6/8 cells pass (Bonferroni over cells, 10 seeds, capture ≥ 0.9); 0 failures; e08 duplicate bit-identical | jobs/D04-C/D04C_REPORT.md |
| D10-C | Unit split + unit-level e-process in EGC | **CONFIRMED** (independent units) | 0/2000 false consolidations in 7 fresh null designs (3 on real confirmation-partition unit structure), Wilson upper 0.0019; 0 failures | jobs/D10-C/D10C_REPORT.md |

## What is confirmed (narrow statements)
- **D04:** on smooth low-dimensional mechanisms with n ≥ 4,096 and d ≤ 200, M1-ms has lower test risk than LightGBM, MLP,
  RFM, SIR, SAVE and MLP-OPG and recovers the latent subspace. The advantage is large with ≥ 2 interacting/nonlinear
  directions and negligible for a monotone single index. With non-Gaussian inputs, recovery needs n = 8,192.
- **D10:** with independent units, unit-disjoint S/V plus a unit-level e-process keeps the false-consolidation rate far
  below α. This holds on fresh synthetic dependence designs and on real unit structures (medicare providers, avocado
  regions, MIP instances). Row-level certification fails under within-unit duplication (23 %).

## What is not confirmed / limits
- D04: no real-data advantage. M1-ms is worst on avocado, beijing and mip and diverges on heavy-tailed mip, as on
  santander in D04-S. Small n, d = 500 and non-Gaussian inputs at n = 4,096 are outside the claim.
- D10: power is low (D10-S). Between-unit and temporal dependence are not claimed. The guarantee is relative to the
  memory reference (R_mip: consolidations under an X-null that beat an overfitting reference).
- No SOTA or novelty claims. Both method families are known.

## Recommended next steps (owner decision)
1. D10 → candidate default: unit-level certification whenever a group column exists (DECISIONS process + equivalence
   tests), then D10-D power work.
2. D04 → only with a registered robustness mechanism before any real-data use; optional D04-C2 for the failed cells.
3. Remaining Wave 1: D01, D07 (GPU) not run; D08 blocked; D12 exploratory. Registered follow-ups: D03-R
   (regression ARD memory), recency context selection for TFMs, detector + flush (see HANDOFF_RV1.md §6–7).

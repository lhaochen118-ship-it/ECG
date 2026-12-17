# W3 re-run with the final code (2026-12-17)

Re-run of W3 full (same units, seeds and data) after two optimizer changes:
1. ε blocks > 256 rows passed as constant data;
2. `warm_start=False`.

Raw: `raw/recheck_final_code/rows.jsonl`. Script: `recheck_compare.py`.

- real units: 100; arm results compared: 2340
- max |Δa| over every arm (incl. W3b): 9.85e-05
- max |Δ TE gain|: 2.36e-07
- deploy decisions that differ: 0 []
- semi-synthetic units: 12; identical `methods` (all per-rep outcomes): 6/12 (row keys: ['elapsed_s', 'kind', 'methods', 'oracle'])

Semi-synthetic detail:
- The per-replicate deploy flag `d` is identical in all 12 units for every method.
- Only the continuous gain `g` and LCB `l` differ, by at most 6.8e-6, in the none/select cells.
- gap and null_shift are bit-identical.

Conclusion:
- All W3 verdicts are unchanged (frozen analysis re-run on the stored rows: same FAIL pattern).
- The cause was cvxpy's default warm start re-using the Clarabel solver. The final code is history-independent:
  the same unit solved in different orders gives identical a.
- W2 and W1 were also produced with warm start: see `results/w2/RECHECK_SMOKE.md` for a smoke-level decision check.

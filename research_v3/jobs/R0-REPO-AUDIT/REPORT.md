# R0-REPO-AUDIT (V3.0, W0) — report

Date 2026-12-14. Remote `claude/determined-noether-885alh` HEAD = `81e58fa25afe…` = audited HEAD (no new commits; no diff
to inspect). Work done in a detached worktree of that commit; no branch switched, nothing committed/pushed.

## Checks run
| check | result |
|---|---|
| Remote HEAD vs audited HEAD | identical (81e58fa) |
| research_v2 unit tests (`pytest research_v2/tests`) | 31/31 pass (80 s) |
| X1b tables + verdict re-derived from `raw/dev.jsonl` by `analyse_x1b.py` | byte-identical to committed files |
| Raw data restore (OpenML) moneyball, bike_sharing_dc, diamonds, wind_ireland | content hash and file sha256 identical to G0-D manifest |
| Environment | packages re-pinned to research_v1/environment.lock (numpy 2.5.5, scipy 1.18.1, sklearn 1.10.0, lightgbm 4.7.0, pandas 3.1.2, torch 2.15.0+cpu) |
| `ops/kq.py` loop | not running, not restarted (CLAUDE.md D-014) |
| Kaggle | 2 new accounts (aliases e14, e15; shared with other projects: their kernels are not touched) |

## Findings that change V3.0 execution
1. **Wilson lower vs upper bound is in code.** `research_v2/lib/report.py::calibrated` returns `wilson(k,n)[0] <= alpha`
   (lower bound). V3 analyses must use the upper bound (`wilson(k,n)[1] <= .05`); research_v3 has its own helper; the V2
   helper is not edited (it documents what V2 verdicts used).
2. **X1b runtime ratio 1.10x is pooled over all units and dominated by n=5000.** Per cell at n=500 M2 takes 1.3–1.5 s vs
   B0 0.1 s (≈13x); at n≈5000 M2 ≈ B0 (GP fit cost is fixed by the 800-row subsample, KRR eigh dominates). D2 reports
   pooled and per-cell ratios; the gate uses the pooled ratio (as X1b) plus per-n medians in the report.
3. **Nominal n is not actual n.** "n=5000" is 940–958 rows on moneyball (whole train split) and 3,944–5,000 on
   wind_ireland (temporal split capped); the n=500 and n=5000 cells of one task share test sets. The 8 cells are not 8
   independent units; D1/D2 report actual n_train and use paired task×rep units for CIs.
4. **Peak memory under-measured.** `tracemalloc` does not see torch allocations; D-track jobs record process RSS peak too.
5. **M1 and M2 are both GP-ARD (marginal likelihood) → LOO-KRR**: M1 = sklearn L-BFGS on 400 rows, M2 = torch Adam on
   800 rows/50 steps. The M2-vs-M1 difference is optimiser/subsample budget only (see R0-PRIOR-UPDATE).

## Confirm-partition usage audit (regression tasks; repo-wide grep incl. logs, results, bench, experiments)
| task | used by | status for track D |
|---|---|---|
| house_prices_ames (1,460) | G0-D fetch/profile log only | **untouched** |
| employee_salaries (9,228) | G0-D fetch/profile log only | **untouched** |
| allstate_claims (188,318) | G0-D fetch/profile log only | **untouched** |
| qsar_tid_11 (5,742; d=1,024) | G0-D fetch/profile log only | **untouched** (high-dim) |
| mercedes_benz (4,209; d=376) | G0-D fetch/profile log only | **untouched** |
| electricity_prices_icon | C3, X2 | **used — excluded** (V3.0 plan listed it as candidate) |
| medicare_charges, avocado_sales, mip2016_runtime | D04-C/D10-C, A5 | used — excluded |
| beijing_pm25 | D04-C, C3, X2 | used — excluded |
"Profile" = target skew / missingness computed at G0-D (metric choice); no model was fitted on these labels.
Classification confirm tasks are irrelevant to D; adult and diabetes130us were used by A5.
Five untouched regression tasks remain for D4 (dev) + D6 (confirm): split 3 + 2 is tight, so D4 will add fresh OpenML
tasks if needed to keep ≥2 for D6.

## Verdict
PASS — repo state matches the audit, V2.1 evidence reproduces from raw, data restored bit-identically; four execution
corrections recorded above.

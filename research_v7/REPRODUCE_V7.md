# REPRODUCE_V7 — how to re-run, verify and audit every V7 result (X0–X6)

## 1. Environment (what produced the committed results, 2026-12-16)
- CPU only, 4 vCPU Linux container, 4 worker processes. No GPU, no Kaggle (every V7 job ran locally).
- Python 3.13.18 · numpy 2.5.5 · scipy 1.18.1 · pandas 3.1.2 · lightgbm 4.7.0 · scikit-learn 1.10.0.
- Run from the repo root with `PYTHONPATH=.` (the analysis scripts are executed by path).
- Seeds: V7 master seed 71000000 (`common/core.make_rng(test_id, replicate, extra)`); X3–X6 real units reuse the V6
  key `research_v6.common.core.make_rng(test_id, seed, "full|<design>|<task>")` so splits/F/candidates are identical to
  V6 W3 (paired comparison). Every number is a deterministic function of (code, data, key).

## 2. Data (never committed; caches git-ignored)
| Used by | Tasks | Where / how to rebuild | Pin |
|---|---|---|---|
| X3, X5 (dev) | bike_sharing_dc (OpenML 42712), wind_ireland (503), qsar_tid_11 (46953), diamonds (46923), employee_salaries (42125), house_prices_ames (42563), moneyball (41021) | `/home/user/rv1_data/raw/<slug>.parquet`, built by `research_v1/jobs/G0-D/select.py` (OpenML); `RV1_DATA_DIR` overrides the path | sha256 in `research_v1/jobs/G0-D/dataset_manifest.csv` |
| X3, X5 (dev) | california_housing (44977) | `/home/user/rv1_data/v5/california_housing.parquet` | sha256 6a7707ea…23c0 (`research_v5/README.md`) |
| X4 (+X5 2nd use) | superconductivity 44964, physiochemical_protein 44963, grid_stability 44973 (drop `stabf`), cpu_activity 44978 | auto-download to `research_v7/data/cache/` by `data/x4_tasks.py` | sha256 in that file |
| X6 | kin8nm 44980, pumadyn32nh 44981, naval_propulsion_plant 44969 (drop `gt_turbine_decay_state_coefficient`), sarcos 44976 (drop V23–V28) | auto-download by `experiments/x6_fresh.py` | sha256 in that file |
OpenML parquet URL: `https://data.openml.org/datasets/<did//10000:04d>/<did>/dataset_<did>.pq` (the API download
endpoint returns a 301 HTML page). A hash mismatch raises an error; it never silently runs on other data.
X0, X1, X2 are synthetic (no data).

## 3. Commands
```
PYTHONPATH=. python -m research_v7.experiments.run <JOB> smoke 4      # quick pipeline check (no lock needed)
PYTHONPATH=. python -m research_v7.experiments.run <JOB> full 4       # requires results/<JOB>/LOCK.json to verify
PYTHONPATH=. python research_v7/results/<JOB>/analysis.py full         # -> summary_full.json, verdict_full.json
```
JOB ∈ X0-AUDIT, X1-CORRECTNESS, X2-SYNTH, X3-DEV, X4-CONFIRM, X5-VARIANTS, X6-FRESH (map in `experiments/run.py`).
The runner is resumable (append-only `raw/full/<JOB>.jsonl`, keyed by (test_id, unit_id)); delete the raw file to start
over. X4 refuses to run unless X2 and X3 gates are PASS (pre-registered).

Wall time on 4 vCPU: X0 < 1 min · X1 ≈ 6 min · X2 ≈ 30 min · X3 ≈ 45 min (qsar_tid_11 ≈ 20 min/unit) · X4 ≈ 5 min ·
X5 ≈ 1 h · X6 ≈ 5 min.

## 4. Expected verdicts (committed `verdict_full.json`)
| Job | Expected |
|---|---|
| X0-AUDIT | GATE_X0 PASS (X0-04 novelty PARTIAL_PASS) |
| X1-CORRECTNESS | 11/11 PASS |
| X2-SYNTH | GATE_X2 PASS (11 PASS, 2 REPORTED) |
| X3-DEV | GATE_X3 PASS (after amendment X3-A1, D-032) |
| X4-CONFIRM | GATE_X4 PASS; temporal NOT_RUN |
| X5-VARIANTS | 6 STRONG_POS, 4 MIXED, 6 MILD_NEG, 0 FAIL; coverage_all, sanity_base_eq_X3, units PASS |
| X6-FRESH | H6a, H6b, H6c CONFIRMED; units PASS |

## 5. Verification tools (run before trusting or extending anything)
- `PYTHONPATH=. python research_v7/tools/audit_v7.py` — every job has protocol/analysis/LOCK (lock verifies = code and
  protocol unchanged since the run), a full verdict, a REPORT mentioning every verdict key; docs and pointers present;
  no Kaggle token. Last run: 146 items, 0 FAIL.
- `PYTHONPATH=. python research_v7/tools/repro_check_v7.py [k] [max_cost]` — re-runs k stored full units per job and
  compares every stored field (timings excluded) with rel. tol 1e-9 → `results/REPRO_CHECK.json`.
  Last run (k = 2, cost ≤ 1): **14/14 units identical** (X0-01*, X0-03*, X1-01|0, X1-06|0, null0_n500|0,
  onebin_n2000|0, E3|wind_ireland|0, IID|moneyball|5, IID|grid_stability|0, IID|cpu_activity|0, X5 E3|wind_ireland|0,
  X5 IID|employee_salaries|0, IID|kin8nm|0, IID|pumadyn32nh|5). *X0-01 (clean working tree) and X0-03 audit the repo state ("X4 task names absent from
  code") and legitimately differs after X4 code was added; it is flagged `stateful`, not a mismatch.
- Re-running every `analysis.py full` (X1–X6) on the committed raw reproduces `summary_full.json`/`verdict_full.json`
  byte-identically (checked 2026-12-16: `git status` clean afterwards).
- Lock check alone: `python -c "from research_v7.common.lock import verify; print(verify('research_v7/results/X6-FRESH'))"`.

## 6. Pitfalls
- Adding any file to `research_v7/common/` or `research_v7/saberx/` breaks every existing lock (glob hashing). Put new
  code in `experiments/<new_module>.py` (as X5/X6 did) or a new folder.
- A new job's `smoke` level may reuse the full rng key of seed 0 (X6 does) → smoke = reading a real result; lock first.
- X5 `real_unit` dispatches the loader by `test_id` (`X4-01` → X4 loader, else the module-level `load_task`, which X6
  monkeypatches). Keep that in mind when adding a new confirmation job.

## 7. V6 (SABER V6.0, run in the same chat) — same layout
- Jobs W0-AUDIT, W1-CORRECTNESS, W2-SYNTH, W3-DEV (W4 NOT_RUN, gate-blocked):
  `PYTHONPATH=. python -m research_v6.experiments.run <JOB> full 4`, analysis `research_v6/results/<JOB>/analysis.py full`.
  Same data as X3 (dev tasks), same environment. Proofs: `research_v6/THEOREMS_PROOFS_V6.md`; audit
  `research_v6/tools/audit_v6.py`. Diagnostics D1/D2 (motivation of V7): `research_v6/diagnostics/d1_penalty_anatomy.py`,
  `d2_certify_menu.py` → `diagnostics/results/*.json`, summary `diagnostics/README.md`.
- `PYTHONPATH=. python research_v7/tools/repro_check_v7.py 2 1 v6` (2026-12-16): **8/8 units identical**
  (W0 0 and 3, W1 0 and 4, W2 null0_n500|0 and mixed_n500|1000, W3 E3|wind_ireland|0 and IID|moneyball|5) →
  `research_v6/results/REPRO_CHECK.json`. Re-running the W1–W3 analyses reproduces their summary/verdict files
  byte-identically.
- Fields excluded from the comparison: per-rep runtimes (`rt`, `rt_*`), timings, and the git HEAD recorded by W0.
  X0-01 (clean working tree) and X0-03 (repo-state audit) are flagged `stateful`.

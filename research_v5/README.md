# research_v5 — ECG CSRA test execution (spec V5.1)

Spec package (as received): `spec/`. All V5 code lives here; `ecl/`, `ecl/_reference/`, `ops/kq.py` and the
production defaults are untouched (checked by C0-01). The old kq loop stays OFF.

| Path | Content |
|---|---|
| `protocol/global_config.json` | registered alpha / gamma / delta, sizes, master seed 51000000 |
| `common/` | seeds (`make_rng`), exact CP bounds, `normalize_gain`, vectorised e-process (`eproc.py`), splits, append-only raw writers, protocol lock (`lock.py`), pre-registered analyses (`analysis.py`) |
| `track_e/frozen_base_crb.py` | FrozenBaseCRB: frozen F trained on H, whole residual learner cross-fitted on S, V for certification only, prediction = F(X) + the exact clipped segment certified on V |
| `track_e/sim.py` | E1/E2 generators, LightGBM-on-H base, oracle base |
| `track_p/` | IUT components, global vs group-conditional streams, predictable bottleneck allocator |
| `track_s/` | finite-bin ratio set (verbatim spec reference + error-budget check), shift simulator |
| `experiments/` | job definitions (`e_jobs.py`, `p_jobs.py`, `s_jobs.py`) and the runner `run.py` |
| `tests/` | W0/W1 suites: `test_c0.py`, `test_e0.py`, `test_p0.py`, `test_s0.py` (`V5_LEVEL=smoke|screening|full`) |
| `results/<JOB>/` | `protocol.md`, `protocol.sha256`, `LOCK.json`, `analysis.py`, `raw/<level>/<test_id>.jsonl`, `summary*.json`, `verdict*.json`, `REPORT.md` |

Run a job (refuses unless its lock verifies):

```bash
python -m research_v5.experiments.run E2-CONTROLS full 4
python research_v5/results/E2-CONTROLS/analysis.py full
```

Status and results: `STATUS_V5.md`. Full handoff (hypotheses, reasoning, deviations, next steps): `HANDOFF_V5.md`.
Per-track final report: `FINAL_REPORT_V5.md`. Per-job reports: `results/<JOB>/REPORT.md` (`python research_v5/tools/make_reports.py`).
Task usage ledger (pick untouched tasks for W4 from here): `DATA_USAGE_LEDGER.json`.
Restore raw datasets from OpenML (sha256-checked): `python research_v5/tools/restore_data.py <repo_root> slug1,slug2`.
california_housing (V5 only): OpenML 44977 → `/home/user/rv1_data/v5/california_housing.parquet`, sha256 6a7707eaff0d367045128aa474d623524893e6b394b598ec508aa7dfcf8423c0.

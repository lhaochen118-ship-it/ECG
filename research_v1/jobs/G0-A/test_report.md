# G0-A — code integrity and reproducibility (runbook §2)

Commit tested: `3b43b5b` (branch `claude/determined-noether-885alh`, built on the historical EGC code
merged from `claude/egc-stronger-memory @ 9e3a996`; historical branch untouched). Machine: 4 vCPU, 15 GB, no GPU.
Machine-readable: `checks.json`; logs: `raw/`.

| Test | Status | Evidence |
|---|---|---|
| G0-A-01 clean environment | PASS | `research_v1/environment.lock` (pip freeze + env JSON), sha256 7db27e21…; Python 3.13.18, torch 2.15.0 (CPU), tabicl, numpy 2.5.3 |
| G0-A-02 full unit suite | PASS | 31/31 (`raw/pytest_full.log`); note: `test_egc_tfm*.py` use `FakeTFM` mocks |
| G0-A-03 reference equivalence | PASS | optimized `ecl.egc.EGC` vs `ecl/_reference` on 6 fixed synthetic cases (additive/pair × n 300/800/1500): certified and refit predictions bitwise equal (tolerance 0, predeclared) |
| G0-A-04 determinism | PASS | same fixed-seed job in two fresh processes: identical split, max |Δ| = 0 for certified and refit predictions |
| G0-A-05 numerical edge cases | PASS | 10 cases (constant col, duplicates, all-missing col, one-class, n<d, d>n, near-singular, extreme feature/target scales, 1 % rare class): no silent NaN / invalid probability; rare class now raises an explicit `EGCClassifier:` input-contract error |
| G0-A-06 real TFM integration | PASS (CPU) | new `tests/test_memory_tfm.py`: `TFMMemory` batched path vs stock `TabICLRegressor` with the real `tabicl-regressor-v2-20260212.ckpt`, max |Δ| ≤ 1e-5 (measured ~4e-7); GPU re-check pending (Kaggle) |
| G0-A-07 provenance | PASS | `research_v1/lib/prov.py` refuses a row with any missing required field (28 fields of RESULT_SCHEMA) |

## Defects found and fixed (all before recording the final run)
1. **RC-09 confirmed:** `ecl/memory_tfm.py` cited `tests/test_memory_tfm.py`, which did not exist — the real TFM path
   had no integration test. Added.
2. **G0-A-05 (first run): unhandled crash.** `EGCClassifier.fit` with ~4 positives in 400 rows died inside sklearn
   (`train_test_split`/`StratifiedKFold`). Now raises an explicit contract error naming the class counts; outputs for
   valid inputs unchanged (`tests/test_equivalence.py`, `tests/test_egc_clf.py` pass).
3. **My own test error (kept, not hidden):** two drafts of `test_constant_label_column` asserted that stock TabICL
   reproduces a constant context label to 1e-4 / 1e-3; it does not (2.4965–2.5035). That is model behaviour, not
   integration; the assertion was dropped. Failed run: `raw/run2_checks_FAIL_constant_assert.json`.

## Caveats
- `tree_dirty=true` in G0-A-07 is caused by this job writing its own outputs under `research_v1/jobs/`.
- G0-A says nothing about statistical validity (G0-B) or baseline strength (G0-C).

**Verdict: G0-A PASS** (CPU). GPU equivalence for TabICL (rel 1e-3) to be added when the Kaggle runner is up.

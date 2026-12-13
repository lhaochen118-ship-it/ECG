# G0-C harness smoke on synthetic data (12-12, before the 6-task smoke)

First end-to-end test of the G0-C harness on one synthetic parquet (`syn.parquet`:
regression `yr` IID split + binary `yb` group split on `grp`), run locally on CPU.
`out/` = first attempt (27 rows), `out2/` = re-run after a harness fix (3 rows).
Rows carry commit 09aaedc. Kept only as provenance: it is a harness check, not evidence.
The real smoke is `research_v1/jobs/G0-C/raw/smoke_local/`.


# README_AGENT — ECG Research Package V1.0

## Start here
1. Read `RESEARCH_MASTER_PLAN.md`.
2. Read `ROOT_CAUSE_AUDIT.md`.
3. Read `RESEARCH_DIRECTIONS.md`.
4. Read `PRIOR_ART.md`.
5. Read `HYPOTHESES.md`.
6. Validate `EXPERIMENT_REGISTRY.json`, `EXECUTION_PLAN.yaml` and `EXPERIMENT_DEPENDENCY_GRAPH.json`.

## Repository state
- Branch audited: `claude/egc-stronger-memory`
- Commit audited: `9e3a996933f4d11f1589a1728bf876bcf7daed33`
- Historical EGC orchestration loop is stopped under D-014.
- Do not restart the loop, change branches, commit, open PRs or delete historical data without explicit owner approval.

## What to do first
Execute Wave 0 only after the owner authorizes implementation:
- G0-A: reproducibility/provenance.
- G0-B: statistical protocol repair.
- G0-C: baseline refresh.
- G0-D: fresh data curation.

After G0 passes, run D01-S through D12-S independently. A direction's failure must not block another direction.

## Non-negotiable rules
- Never use a historical holdout as a fresh confirmation set.
- Never treat folds/seeds/regimes as independent datasets by default.
- Freeze code, configs, checkpoint hashes, dataset hashes and split hashes before confirmation.
- Preserve negative results.
- Use the exact model licenses; do not distill from restricted outputs.
- Distinguish certified and refit predictors.
- Do not claim Huber-risk guarantees for RMSE.
- No hyperparameter spam; max three predeclared levels for a primary parameter in screening.

## Result provenance
Every result row must include job, direction, hypothesis, code commit/hash, environment, model/checkpoint, dataset/split, seed, primary metric, confidence interval, runtime, memory and artifact path.


## Exact execution specification (V1.1)
Before implementing any research direction, read `AGENT_EXECUTION_RUNBOOK.md`.
It defines the exact Wave-0 checks, dataset regimes, synthetic generators, test cases,
baseline/control arms, ablations, metrics, seed counts, pass/fail gates and required
reports for D01-D12. `TEST_CASE_MATRIX.json` is the machine-readable counterpart.
`DATASET_MANIFEST_TEMPLATE.csv` and `RESULT_SCHEMA.json` define required metadata.
`AGENT_START_PROMPT.txt` is the copy/paste instruction for the Coding Agent.

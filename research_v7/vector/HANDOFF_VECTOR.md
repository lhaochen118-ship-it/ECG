# VECTOR — HANDOFF (read STATUS_VECTOR.md first)

## Map
- `core/` certificate (prepare/certify/certify_union, T13 ray, population/batch modes), noise geometries (T3, T3*, coord,
  ray, ray2, select, union, colopt), optimizer (cvxpy/Clarabel DPP + vertex/centroid/ray proposals), weights, contrast.
- `baselines/comparators.py` scalar_V5, wltt, saber_sharp/gruss (J = 4 overlap bins), direct_target, screened_lower.
- `experiments/` w0_audit, w1_correctness, w2_synth, w3_replay, run.py (LPT pool, resume, shards, OOM-safe), common.py.
- `protocols/lock.py` lock/verify; `ops/kshard.py` Kaggle CPU shards (probe/push/status/pull/merge).
- `results/w*/` protocol.md (registered BEFORE run), analysis.py (frozen), LOCK.json, REPORT_*.md, summary_*.json, raw/.
- `reports/` reconciliation, prior_art (no unresolved duplicate; T12 OPEN), theorems (T1–T7, T10, T13–T15, T3*), data_audit
  (W4 not runnable: 2 fresh families), OPS_NOTES. `claims.json` ledger.

## Timeline of decisions
1. Primary noise geometry = coord, chosen by a pre-lock dev probe (seed namespace DEVPROBE), recorded in w2/protocol.md.
2. W2 locked -> smoke -> screening (Kaggle) -> REPORT_review -> full (14 shards): GATE_W2 PASS 20/21 (+2 report-only).
3. W3 locked -> smoke -> screening: R3-03 NEG (primary 0 deployments). REPORT_review diagnosed the population terms.
   W3b variants registered in a protocol addendum and the job re-locked BEFORE any full read; gate unchanged.
4. W3 full: GATE_W3 FAIL (R3-03, R3-05 NEG). W4 not run.

## Code review (D-033 FAIL rule) for R3-03
- Same certify path gives power 1.0 on the semi-synthetic `none`/`gap` (real covariates, W2 law) -> data path, transform,
  phi and the optimizer work on real inputs.
- batch vs population mode differ only by 2 t_b||a||_1 + t_Q||a||_1^2; batch deploys 20/20 bike units, population 0/20
  -> the population terms (Hoeffding on the [0,1] range at m = |M|) exceed the attainable gain (~.010 for the best candidate).
- Range-scaled population terms (vecb_clip_pop, clipped |d_k| <= M_k) still 0: on bike M_k is not small enough.
- No split leakage (assert_disjoint + check_isolation in every unit); X3 CMM replay 100/100 (exact rng stream).
- Verdict: method limitation, not bug.

## Post-hoc diagnostic
`python research_v7/vector/results/w3_diag/diag_lcb.py` (~2 min). It splits the LCB into its terms on 30 real units.
Result: the population term is 35–900× the plug-in gain on temporal tasks; on IID tasks the plug-in gain is ≤ 0 (`DIAG.md`).

## W5 (next batch, 2026-12-17)
- Files:
  - `experiments/w5_batch.py` (T5-EB lemma in the docstring, `eb_pop_terms`, `eb_pop_certify`, bins φ, union, diagnostics);
  - `results/w5/` (protocol + amendment W5-A1, analysis, LOCK, REPORT_{smoke,screening,review,full}, FINDINGS.md).
- Run: `python -m research_v7.vector.experiments.run w5 w5_batch full`, then
  `python research_v7/vector/results/w5/analysis.py full` (~5 min locally).
- W3 re-run with the final code: `results/w3/raw/recheck_final_code/`, compared by `results/w3/recheck_compare.py`.

## Reproduce
```
cd /home/user/ECG
gunzip -k research_v7/vector/results/w2/raw/full/rows.jsonl.gz      # (and screening) before re-running w2 analysis
python -m research_v7.vector.protocols.lock verify w3                  # all four jobs verify
python -m research_v7.vector.experiments.run w3 w3_replay full        # resume-safe; ~7 min on 4 local cores
python research_v7/vector/results/w3/analysis.py full
python -m research_v7.vector.experiments.run w2 w2_synth full --shard i/14   # or ops/kshard.py push/pull/merge
```
Notes: Kaggle env numpy 2.1.3 / scipy 1.16.3 / cvxpy 1.6.7 (run_meta.jsonl records versions per shard); Clarabel may
warn "Solution may be inaccurate" — harmless, certify recomputes the bound in numpy. R3-08 needs
`research_v7/results/X3-DEV/raw/full/X3-DEV.jsonl` (V7 X3 rows) and the V5 data cache.

## Next steps
See NEXT_BATCH_VECTOR.md and docs/SESSION_INDEX_V8.md §4. W4 needs owner input: >= 12 fresh task families (only 44974, 44975 untouched).

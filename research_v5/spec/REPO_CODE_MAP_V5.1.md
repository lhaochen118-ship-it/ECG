# ECG V5.1 — Repository Code Map and Integration Notes

## Audited reference files

- `ecl/evalue.py`: `MixtureBettingEProcess`, fixed `DEFAULT_GRID`, `log_threshold`; use as certification engine.
- `ecl/losses.py`: `HuberLoss.from_targets(y_S)`; its `diff_bound(M)` returns `delta_H*M`.
- `ecl/candidates.py`: `Spec`, `base_library`, `make_block`, `pair_library`; candidate blocks are fitted on residuals.
- `ecl/core.py`: `_crossfit`, `_advance_folds`, `_fit_block`, `_step`, `_certify_path` are useful reference patterns.
- `tests/test_evalue.py`: direct/vectorized e-process equivalence and null/power tests.
- `tests/test_equivalence.py`: project rule that optimized production code must remain equivalent to reference.
- `bench/synth.py`: immutable synthetic generators already used by previous experiments.
- `research_v3/STATUS_V3.md`: V3 source-of-truth results.
- `research_v4/PLAN_V4.md`: V4 draft only; do not assume its jobs ran.

## Critical ECL integration warning

Current `ECL._build_path()` initializes `uS` from a constant `f0_`, and current `ECL.decision_function()` initializes output from `self.f0_`. That is correct for ECL's own intercept-based learner but incorrect for CSRA's external frozen base F.

V5 implementation must:
1. initialize every fold's `u_tr/u_te` from `F(X_train)/F(X_heldout)`;
2. initialize full-S path from `F(X_S)`;
3. pass `F(X_V)` as the certification baseline;
4. override prediction to start from `F(X)` and apply the same clipped segment as certification.

Do not patch `ecl/`. Implement this in `research_v5/track_e/`.

## Recommended first implementation

Build the ratio-set helper and e-process adapter first; they are small and independently testable. Then implement FrozenBaseCRB with one candidate family (`CONST`, `LIN`) and 3 folds. Only after E0 passes, enable SHAPE and PAIR and the full family registry.

## Current repository restrictions

- New work only under `research_v5/`.
- Do not modify `ecl/`, `ecl/_reference/`, production defaults or `ops/kq.py`.
- Keep old loop OFF.
- No branch switch, commit, push or project-state mutation without owner approval.
- Use append-only raw JSONL; keep failures and aborted units.

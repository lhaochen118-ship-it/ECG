# E0-CORRECTNESS — REPORT (S0, local CPU)
Verdict: **PASS** (5/5 required checks; 7 tests incl. 2 null smoke runs). `ecl/` unchanged (tests/test_equivalence.py 5/5).
Implementation: `research_v4/lib/crb.py` — CRB(EGC) port of ecl/egc_tfm_clf_offset.py (binary TFM offset, V0 J3.4)
to regression with a black-box base (default LightGBM, early stopping on an inner split of its own context).
| check (PLAN_V4 E0) | test | result |
|---|---|---|
| (1) 0 certified steps ⇒ predict bit-identical to base on S | test_noop_is_base_bit_identical | pass |
| (2) changing y_V leaves base, proposals, η and blocks bit-identical | test_yV_does_not_change_base_or_path | pass |
| (3) behaviour vs EGC: CRB is the additive-offset variant (W = 0), not EGC's joint smoother; replaced by: certifies and gains when the base is weak (mean base) | test_certifies_when_base_is_weak | pass (structural difference documented, as allowed by the plan) |
| (4) seed determinism | test_deterministic | pass |
| (5) no label leakage into offsets: lookup-table base returns y only for rows in its context; all S offsets (path + folds) are 0 | test_no_label_leakage_into_offsets | pass |
Runtime (synthetic d=10, 1 thread): n=500 1.3 s, n=2000 8.3 s, n=5000 10.2 s per fit; LGB_full 0.1–0.4 s → CRB is
12–33× LGB_full (16 base fits from the cross-fits + proposals). E1 (600 units, n ≤ 2000) ≈ 1–1.5 h on 2 kernels × 4 workers.
Finding that changes the plan (amendment A4, adopted before any E run): E3 gate (4) "runtime ≤ 3× LGB_full" is
unattainable by construction (≥ 16 base fits). Replace with: runtime CRB ≤ runtime of LGB_tuned (Optuna 30 trials
with 3-fold CV ≈ 90 fits), and report the ratio to LGB_full.
Smoke observation (not a result, unlocked): holding out V costs the base a lot at n=2000 (base_S RMSE .60 vs
LGB_full .48 on one synthetic draw) → E3 gate (3) and F1 (cross-fit) are the decisive questions.

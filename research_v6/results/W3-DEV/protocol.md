# W3-DEV — protocol (V6.0 SABER, R3-01..R3-06; eight V5 DEVELOPMENT tasks only)

Code `research_v6/experiments/w3_development.py`, pipeline `research_v6/saber/pipeline.py`. Locked before screening/full.
Development smoke (1 seed: bike E3, bike E3b, moneyball) was run only to check the code. Seen there: with the registered
primary L_w = .25, bike was NO_UPDATE. With L_w=0 it would have certified. **L_w stays at .25** (fixed in protocol/global_config.json
before any V label was seen). After the smoke run, one change was made to the baselines only: S_pointwise/WLTT use the 4 inner bins (OOS rows merged into the edge bins),
because SABER's OOS bins (zero source mass) would otherwise force them to abstain. This change only helps those baselines.

## Designs (unit = design × task × seed; seeds 1/5/10 at smoke/screening/full)
- **R3-01 E3 replay** (bike_sharing_dc, wind_ireland): time-ordered H 50 / S 20 / V 15 / T 15 (V before T). T is cut into blocks
  (bike 24 h, wind 7 d); blocks are split at random, half to U_T^mass (X only) and half to T_eval.
- **R3-02 E3b replay** (same tasks): H 50 / S 20 / deployment 30% in blocks, blocks to V or T at random; T blocks to U_T^mass / T_eval as above.
  V rows are consumed in random order.
- **R3-03** six non-temporal tasks (moneyball, diamonds, house_prices_ames, employee_salaries, qsar_tid_11, california_housing):
  split_hsvt 50/20/15/15 (whole groups for grouped tasks). T is split at random into U_T^mass / T_eval (by group if grouped).
- U_S^design = covariates of the S rows. S = whole S-pool, V = whole V-pool (V5 amendment A1 "full").

## SABER (registered)
F = LightGBM on H (early stopping on an inner H split). Path-only builder on S (V5 candidate library, SHAPE/PAIR restricted to F's top 20
features when d>20). Partition P-FSCORE: 4 equal-mass bins of standardised F(x) on U_S^design, plus 2 out-of-support bins (always inactive);
metric |s−s'|, h_j = bin width. Gate p_min .01, n_min 30. Caps M_j = .995 quantile of |G| on S rows of the bin. Huber δ = 1.345·MAD(y_S).
α=.025 over (active × 4 scales), δ=.025, γ=0. **Primary L_w = .25**. Curve L_w ∈ {0,.25,.5,1} (R3-05). Deploy iff CERTIFIED_IMPROVEMENT.

## Arms (all scored on T_eval with the same Huber δ; gain = loss(F) − loss(arm), positive = better)
F_frozen; SABER; SABER_fixed (grid {0,1}); SABER_local_no_cert (lesion: best empirical scale per bin, always deployed);
SABER_global_uncert (F + clip(G, ±M_global)); S_pointwise (V5 S, global patch); WLTT (Almeida 2025, plug-in weights, grid,
Bonferroni); LTT_global (aLTT-style global scale selection, no shift); CRB_global_cert / CRB_global_uncert (V5 FrozenBaseCRB on S,V);
LGB_retrain_HS / HSV; LGB_recent_only_S / SV; LGB_recency_weighted_HS / HSV (temporal only; weight 0.5^((t_max−t)/τ),
τ = time span of S); LGB_tuned_HS (6-config grid); ScoreStop (Huber LightGBM boosting from F on S, stop at the first tree with score
statistic ≤ χ²₁(.95) on V). SABER_Lw{0,.25,.5,1}.

## Verdicts (analysis.py)
R3-01 PASS: no deployed non-zero scale in an inactive bin (all units) and no certified SABER update with negative target gain in E3.
R3-02 / R3-03 / R3-05: REPORTED (gain, certificate, abstention, L_w curve; no retuning).
R3-04 PASS: recent-only and recency-weighted arms present in every temporal unit (comparison reported).
R3-06 PASS: in every unit the plan is unchanged after V labels are used. In seed-0 units, the plan rebuilt with the same S is identical and
the certificate responds to y_V mutation only.
**W3 gate (spec):** R3-01 PASS; SABER mean target gain > 0 on ≥ 3 of 8 tasks (temporal tasks taken from E3b); SABER certification rate >
S_pointwise rate (all units); ≥ 1 temporal task where SABER's mean gain beats LGB_retrain_HS and both recency-weighted arms; no failed units.
If no temporal task survives the recency-weighted baselines → the temporal claim is dropped (spec).

## Amendment W3-A1 (2026-12-15, after screening, before full; no full result exists)
- **Screening:** 9/50 units (IID diamonds ×3, california_housing ×2, employee_salaries ×4) stopped with "observed D violates [−B,B]".
- **Cause: floating-point round-off, not a logic error.**
  - |D| ≤ δ·a·M_j holds exactly, because G is clipped to ±M_j and Huber is δ-Lipschitz (A0-05: 0/1e6).
  - These tasks have |y| ~ 1e4–1e5, so the Huber losses are ~1e7–1e10, and their round-off exceeds the absolute tolerance TOL = 1e-10.
- **Fix (`common/betting_cs.py`):** tolerance = 1e-10 + 1e-9·max(1,B). Values inside the tolerance are clipped to [−B,B], as before.
  - Inputs that did not raise before give bit-identical output, because the clip is unchanged and only the error condition is relaxed.
  - Every completed W0/W1/W2 unit therefore stays valid. Their locks are re-issued with the old LOCK saved as `LOCK_pre_W3A1.json`.
- The screening verdicts were already computed with the failures included (`summary_screening.json`, W3_GATE FAIL with 9 failed units).
  The 9 failed units are NOT re-run at screening (to save CPU). Full (10 seeds, which include the same task × seed combinations) runs under the fix.
- No arm, rule, parameter or task was changed. Full runs after this amendment.

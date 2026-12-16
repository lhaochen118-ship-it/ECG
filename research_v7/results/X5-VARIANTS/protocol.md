# X5-VARIANTS — protocol (EXPLORATORY; locked before full run; rule D-033)
Purpose: the V7 directions that were mildly negative (E1 PrPl-EB, E2 control variate, E3 probe, P-X3 low IID power of
CMM) get variants/other setups before any verdict. Code review findings that motivated the variants are in
x5_variants.py docstring (B/sd(D) ~ 20–30 on real tasks → loose bound wastes betting power).
Units: the 100 X3 dev units (identical rng/splits/F/candidates) + 40 units on the X4 tasks (SECOND USE, not a fresh
confirmation) + coverage units X5-COV (5 laws × n ∈ {100,1000,5000} × 1000 reps).
Selectors: see x5_variants.py docstring (base_betting = X3 CMM-betting, sanity check).
Harm = selected != F and T_eval Huber gain < 0. Regime A = E3b + IID (dev + X4). Captured = gain / oracle_any (oracle over
all candidates × clip levels), units with oracle_any > 0.
Verdict per selector (D-033 ladder, vs base_betting):
 FAIL      : regime-A harm one-sided 95% CP LOWER bound > .10, or any coverage cell with CP lower > .025 (clearly invalid).
 STRONG_POS: harm CP upper <= .10 AND regime-A deployments >= base + 10 AND mean captured (regime A) >= base + .10.
 POS       : harm CP upper <= .10 AND (deployments > base OR captured > base), not worse on both.
 MIXED     : better on one of (deployments, captured), worse on the other, or harm CP upper > .10 without FAIL.
 MILD_NEG  : harm ok but not better than base on either metric → further variants (NEXT_BATCH).
 Probe variants: evaluated on E3 (regime B) only: deployments, harm, captured vs base.
Sanity: base_betting selection must equal X3 CMM-betting selection on the 100 dev units (code check).

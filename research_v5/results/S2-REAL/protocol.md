# S2-REAL — four real source/target pairs for shift-robust certification (S2-01)

Track S, wave W3. Registered 2026-12-14 after the S1 full gate and BEFORE any S2 run. Code:
`research_v5/experiments/s2_real.py` (uses `p2_real.patch_from_S`, `e3_real` helpers, `track_s/ratio_set.py`;
exact code = the commit containing this file). Development tasks only.

Pairs and bins (pre-declared from covariates; target labels sealed until scoring):
1. diamonds_carat — covariate-selection pair on carat bins (edges .4/.7/1.04): row -> source w.p. a_b =
   (.6,.45,.3,.15), target w.p. c_b = (.15,.3,.45,.6) (exclusive). P_T(Y|X) = P_S(Y|X) and the ratio is exactly
   piecewise constant on the bins by construction: theorem assumptions HOLD; true w known (coverage checked).
2. california_income — same construction on medianIncome bins (2.56/3.53/4.74).
3. bike_year — natural pair: first vs second half of the time order (~2011 vs ~2012); bins = season.
   Covariate shift only ASSUMED (demand trend => concept shift likely): stress/illustration, not certified evidence.
4. wind_decade — natural pair: first vs second half of 1961–1978; bins = quarter. Assumption doubtful.
Source pool -> H 50 / S 20 / V 15 / U_S 15 (labels dropped); target pool -> U_T 50 (labels dropped) / T_T 50.
F = LightGBM on source H; ONE patch from S (S path, S-only clip M); D' = (Huber(F) - Huber(F+patch)) / (delta*M).
alpha = .025, delta_ratio = .025 (total .05), gamma = 0, CP tails delta/(4J), ABSTAIN if a source-bin count is 0.
Comparators at total .05: unweighted, plug-in, oracle (selection pairs only).
Seeds: smoke 1 (diamonds_carat), screening 3, full 10.
Reported per pair: bin counts, pL/pU/qL/qU, W_max, abstention, certificate, target T gain (normalised, relative),
false_cert_T = certified AND target T gain <= 0, coverage of the true w (selection pairs).
Verdict (registry: coverage diagnostics, finite W_max, target risk scored only after certificate): REPORTED, with
a SAFETY FLAG if false_cert_T occurs on the assumption-holding pairs with CP upper > .06 over their units.

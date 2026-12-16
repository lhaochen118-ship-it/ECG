# X3-DEV — protocol (locked before full run; DEVELOPMENT tasks only, never called confirmation)
Replay of V6 W3 units (designs E3, E3b on the 2 temporal tasks; IID on the 6 non-temporal tasks; seeds 0..9; identical
splits, F and SABER plan as W3 via research_v6 make_rng keys). Labels of T_eval are opened only to score arms.
Regime A (V from the deployment distribution): E3b and IID. Regime B (V from S period, T later): E3.
Arms: SABER-X at L_w in {0,.25,.5,1} (Gamma_j = exp(L_w h_j)); Gamma*; V6 SABER L_w=.25 state; candidates saber_global,
retrain_HS, recent_only_S, recency_weighted_HS (temporal) built from H+S only, clipped at the .995 quantile of |c-F| on S;
CMM selectors betting (PRIMARY), prpl, cv, ttest (reference, not anytime-valid), probe (E3 only, 100 labelled rows of M).
Harmful deployment = selector picks a candidate != F and its T_eval Huber gain < 0.
Gate GATE_X3 = PASS iff all of:
 (a) CMM-betting harmful deployments over regime-A units: one-sided 95% CP upper <= .10;
 (b) E3b mean captured fraction of oracle gain (selected gain / max(0, best candidate gain), units with oracle > 0) >= .5;
 (c) P-X2: SABER-X L_w=.25 CERTIFIED_IMPROVEMENT on >= 8/10 seeds for E3b bike_sharing_dc AND >= 8/10 for E3b wind_ireland;
 (d) no failed units (100 expected: 2 temporal tasks x {E3,E3b} x 10 + 6 IID tasks x 10).
Amendment X3-A1 (2026-12-16, before any full row was analysed): the original text said "80 expected", an arithmetic
error (E3 units were omitted from the count); corrected to 100. No other change. Old lock kept as LOCK_pre_A1.json.
REPORTED: P-X3 (IID deploy rate and gains of CMM variants), E1 (prpl/ttest vs betting), E2 (cv variance ratios, gains),
E3 probe (harm in regime B with and without probe), Gamma* per unit, naive (uncertified) harm rates, SABER-X L_w curve.

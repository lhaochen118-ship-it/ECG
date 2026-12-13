# C3-TEMPORAL-REAL — protocol (W2 development, locked before run)

Permitted by C1 PASS (S1+S2) and C2 PASS. Development only — no confirmation claim.
Tasks (research_v1 G0-D manifest, screen partition, chronological order from the manifest's time columns):
electricity_nsw (binary, unit = 48 rows = 1 day), wind_ireland (regression, unit = 7 rows = 1 week) — existing;
bike_sharing_dc (regression, unit = 24 rows = 1 day), online_news (regression, unit = 50 articles) — new to D10.
Not used here: beijing_pm25, electricity_prices_icon, kickstarter_projects (confirm partition; reserved for C4).
Split (chronological, never shuffled): T = first 40% rows, D = next 20% (development/diagnostics), V = last 40%.
Models (fixed, no tuning): incumbent = LightGBM (D04-S fit_lgb config) on T; candidate = same config on T + D
(recency refresh). Preprocessing research_v1 NumericPrep fitted on the training rows of each model.
Loss: Brier for binary (L = 1); squared error on y standardised by T mean/sd, clipped at L = 9. Unit statistic
Z_u = mean over the unit's rows of (loss_inc - loss_cand)/L in [-1, 1].
Analyses:
1. Real decision (descriptive): each method run once on the real V stream; report reject / stopping unit and the
   realised mean of Z over V.
2. Real-dependence null: Z_u - mean_V(Z) (realised mean exactly 0, real serial dependence kept), 500 replicates
   by uniformly random circular origin; false alarm = rejection. 3. Power: centred Z + delta, delta = .2 * sd(Z),
   clipped, same origins.
Methods: D10 unchanged (grid); conservative block baseline (means of 5 units, every other block); route 2 with
eps_u = max(rho_hat, 0) * max(Z_{u-1}, 0); route 1 with b = 5, gap g from Prop. 1 using beta(g) = |rho_hat|^g / 2,
alpha1 = alpha2 = .025. rho_hat = lag-1 autocorrelation of the incumbent's per-unit loss on D (never on V).
Both corrections are therefore "envelope estimated on development data": exact only if the envelope holds on V
(labelled; not claimed exact).
Metrics: false alarms (count/500, Wilson), power, median stopping unit, fraction of units discarded (route 1),
lag-1 autocorrelation of Z on V (diagnostic, reported after the fact).
Gate (PASS): a correction (route 1 or 2) is calibrated (Wilson lower <= .05) on all 4 tasks AND has higher power
(or earlier median stop) than the conservative block baseline on >= 2 tasks. D10's own false-alarm rate is
reported; if D10 is calibrated everywhere the conclusion is "no evidence a correction is needed on these tasks".

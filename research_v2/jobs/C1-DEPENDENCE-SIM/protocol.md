# C1-DEPENDENCE-SIM — protocol (S0+S1, locked before run)

Question: where does unchanged D10 (grid mixture e-process over group statistics, alpha = .05) lose calibration
when groups are dependent? Null: every group statistic has marginal mean 0 (E[Z_g] = 0) but the conditional mean
given the past is not <= 0, so the supermartingale argument does not apply.
Group statistic: Z_g = clip(s*(delta + u_g + e_g), -1, 1), s = .3, e_g ~ N(0, .5) iid (within-group average noise),
u_g ~ dependent process with marginal N(0, .5); clipping is symmetric so delta = 0 gives E[Z_g] = 0 exactly.
Designs (stream order = natural order unless stated):
 C0 iid u.  C1 AR(1) rho in {.2, .5}.  C2 Markov regime u_g = m*S_g + N(0, .5 - m^2), S in {-1,+1}, m = .5,
 stay probability {.5 (=iid), .8, .95}.  C3 common shock: blocks of 5 adjacent groups share u (block-constant).
 C4 spatial: nodes on a torus grid (5x10 for G=50, 10x10 for G=100), u = (eta_node + sum of 4 neighbours)/sqrt(5),
 groups visited in a uniformly random order (as D10 shuffles group order).
Methods: D10 unchanged (grid); conservative block baseline: means of consecutive blocks of 5 groups, every other
block kept (gap = 1 block), grid mixture over block means (not exact under dependence; a baseline only).
S1: G in {50, 100}; delta in {0 (null), .2 (alt)}; 300 reps per null cell, 200 per alt cell. Seeds 3e6*(cell+1)+G.
Metrics: false promotion count/total + Wilson CI; power; median stopping group; theoretical effective sample size
for AR(1) (G(1-rho)/(1+rho)).
Gate: PASS (= "a correction is worth building") if at least one practically relevant regime shows naive D10
miscalibration (Wilson lower bound of false-promotion rate > .05) at S1; FAIL (no evidence D10 breaks) otherwise.
S2 (2000 reps at G = 100, 200 for 2–3 miscalibrated regimes, + rho = .8 / persistence .95) only after PASS.
A zero false-positive rate would NOT prove validity under dependence.

## S2 (added 13-12 after S1 PASS; locked before the S2 run)
Regimes: Markov persistence .95 (S1 miscalibrated), common shock blocks of 5 (borderline), AR(1) rho = .8 (new,
as the blueprint asks). G in {100, 200}; 2,000 null reps, 500 alternative reps (delta .2); D10 and block baseline;
seeds 3e6*(100+i+1)+G+10 delta. `python sim_c1.py s2` -> raw/s2.jsonl.
Gate S2 (PASS): D10 miscalibration (Wilson lower > .05) replicates in >= 1 regime at 2,000 reps.

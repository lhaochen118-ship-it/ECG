# P1-SIM — Pareto-safe groupwise certification with predictable label allocation (P1-01..P1-10)

Track P, wave W2. Registered 2026-12-14 before any P1 result. Code: `track_p/pareto.py`, `track_p/streams.py`,
`experiments/p_jobs.py`. Parameters: alpha = .05, B_P = 1, gamma_0 = .05, epsilon_g = .02, m0 = 20 pilot labels per
group, per-group cap 1,500, group budget K x 1,500, global stream cap 4,000, g_floor = .001, grid DEFAULT_GRID.
Global stream: iid population (G ~ prevalence, then D | G), margin gamma_0. Group streams: iid conditional on group,
margin -epsilon. Accept iff global and every group e-process cross 1/alpha (IUT, no Bonferroni across groups).
Paired policies on identical streams: adaptive_bottleneck (spec §5.3; registered no-futility variant: groups with
ghat <= 0 continue with need computed at g_floor), uniform (round robin over ALL groups, the equal-allocation
baseline), active_round_robin (secondary diagnostic: round robin over not-yet-crossed groups).
Stop: all groups crossed, an uncrossed group reaches its cap, or budget exhausted.
D is two-point {-1,+1} with mean mu_g (P1-07: mu_g + scale_g x Rademacher).

Designs (K in {2,5,10}; prevalence balanced / one10 (10%) / rare2 (2%) / rare05 (.5%) for group 0):
P1-01 all mu=.15 (balanced, rare2) [alt]; P1-02 mu0=-.10, others .25 (balanced, one10) [null];
P1-03 rare group mu0=-.30, others .15 (rare2, rare05) [null]; P1-04 all mu=.05 (global at gamma_0) [null];
P1-05 all mu=0 [null]; P1-06 mu0=-.02 (= -epsilon), others .15 (balanced, rare2) [null];
P1-07 null: mu0=-.02 scale .05, others .15 scale .85; alt: all .15, scales linspace(.05,.85) [both];
P1-08 alt: mu linspace(.08,.40) (K=2,5,10); null: mu0=-.10 others .25 (K=5,10);
P1-09 all .15 with a .5% group (K=5,10): pilot check;
P1-10 overlapping groups {A=1},{B=1},{A=0},{B=0} with A~Bern(.3), B~Bern(.4); null: E[D|A=1] = -.02; alt: all .15
(stress only).

Replicates: smoke 100, screening 500, full 2,000 per design (P1-10 also 2,000).
Label cost = global labels + group labels; screening cost (sum_g n_g / prev_g + global) reported separately.

Gates (full only):
1. every null design in P1-02..P1-07 and P1-08(null), every policy: CP upper of false-safe acceptance <= .06;
2. P1-01 power >= .80 for adaptive and uniform in every design;
3. P1-08 alt designs (each of K=2,5,10): median per-replicate relative total-label saving of adaptive vs uniform
   >= .20 and power(uniform) - power(adaptive) <= .05;
4. P1-09: every group receives its m0 pilot before any adaptive allocation in 100% of replicates.
If 1, 2, 4 pass but 3 fails: retain uniform allocation, no adaptive novelty claim (PASS_UNIFORM_ONLY).

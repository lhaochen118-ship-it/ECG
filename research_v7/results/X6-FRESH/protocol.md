# X6-FRESH — protocol (CONFIRMATORY for the X5 clip variants; locked before any X6 unit is run)
Motivation: X5 (exploratory, D-033) found the tighter-clip selectors STRONG_POS in regime A, but the X5 evidence is dev
tasks + a SECOND use of the X4 tasks, and the clip grid (.95/.90/.75) was proposed after seeing the X4/X5 smoke
(cpu_activity). X6 re-tests them on four OpenML CTR23 tasks never used in V1–V7: kin8nm, pumadyn32nh,
naval_propulsion_plant, sarcos (sha256-pinned, drops pre-registered in x6_fresh.py). Design IID, seeds 0..9 (40 units).
Unit = locked X5 real unit (same candidates, clips, selectors, alpha = .025). Harm = selected != F and T Huber gain < 0.
Captured = gain_T / oracle_any (units with oracle_any > 0).
Primary hypotheses (each judged separately, no multiplicity correction across the 3 since each is a deploy rule with its
own per-unit guarantee):
 H6a menu_clips, H6b clip90_betting, H6c fixseq_clip90 vs base_betting.
Ladder (D-033, n = 40, thresholds scaled from X5's 120 units):
 FAIL      : harm CP lower (one-sided 95%) > .10.
 STRONG_POS: harm CP upper <= .12 AND deployments >= base + 5 AND captured >= base + .10.
 POS       : harm CP upper <= .12 AND (deployments > base OR captured > base), not worse on both.
 MIXED     : better on one, worse on the other, or harm CP upper > .12 without FAIL.
 MILD_NEG  : harm ok, not better than base on either.
 (CP upper for 1/40 harms = .114 <= .12, so a single harm does not by itself block POS.)
H6x CONFIRMED iff its verdict in {STRONG_POS, POS}. All other X5 selectors are reported with the same ladder (secondary).
Also reported: per-task deployments/captured/harm, oracle_any > 0 count (power ceiling), B/sd(D).
Disclosure: no X6 unit was run before this lock (the smoke level reuses the full rng key of kin8nm seed 0, so smoke is
skipped and the full run is the first run).

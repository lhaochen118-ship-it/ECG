# A2-DUAL-ESTIMAND — S1 report (13-12)
- Hypothesis: cluster- and participant-average gains must be tested separately; a bounded-increment e-process for
  Delta_P is valid under a known cap N_max (THEORY.md: direct corollary, no novelty).
- Protocol: protocol.md (locked ad92d4d). Code sim_a2.py. Cases: 14 design x cell combinations x G {50, 100},
  300 reps; C-ep, P-ep, row-naive, cluster bootstrap, CS inversion; S5 wrong cap. Skipped: none.
- Results (A2_TABLES.md): C-ep and P-ep calibrated in every null of their own estimand. Reversal (Delta_C = +.175,
  Delta_P = -.029), G = 100: C-ep detects Delta_C > 0 in 300/300; P-ep never claims Delta_P > 0 (0/300) but also
  never detects Delta_P < 0 (0/300): the N_max-scaled participant test is valid but nearly powerless when N_max >>
  E[N] (CS width for Delta_P .35-.80 vs .18-.22 for Delta_C). Row-level naive test (targets Delta_P, ignores
  clustering) is invalid: 28-30/300 false rejections in the balanced null, 81-91/300 in nullP cells. Cluster
  bootstrap (fixed-sample diagnostic) behaves like the C estimand. S5 (wrong cap 50 vs sizes 5/100): the clipped,
  halting and truncating variants made 0 false claims — the predicted anti-conservative failure was NOT observed at
  S1 (the truncated drift .019 per group is too small to cross at G <= 100).
- Verdict: **PASS** (tags: participant_test_low_power, S5_failure_not_shown).
- Compute: ~3 min, 1 core. Next permitted: A2 S2 (G 100/200, 2,000 null / 500 alt).

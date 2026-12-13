# A5-REAL-GROUPED — W2 development report (13-12)

- Hypothesis: on real grouped data the dual-reference rule never certifies a false FEATURE_SIGNAL, an incumbent-only
  rule does promote feature-free candidates, and the rule keeps useful power where the candidate truly helps.
- Protocol: protocol.md (locked before the dev run; S0 smoke fixed one dtype bug — string columns in
  corporate_credit_rating — before the lock). Code sim_a5.py, analyse_a5.py. Data: DATASETS.md (agent search,
  profiling only).
- Cases run: 4 A5-dev tasks (parkinsons 42 subjects, nba 281 players, corporate credit 593 firms, us_crime 46
  states) x {real, xnull} x 20 group-split seeds = 160 units, 0 failures, ~3 min on 2 workers. Skipped:
  TabPFN/TabICL baselines (GPU; not needed for the validity question); A6-fresh tasks not opened.
- Results (A5_TABLES.md):
  - Validity: false FEATURE_SIGNAL in xnull 0/80 (aGRAPA) and 0/80 (grid). No subgroup (size-tercile) harm flagged.
  - Semantic gap on real data: the incumbent-only rule promotes in 40/80 xnull runs (nba, corporate: the
    memorising 1-NN incumbent is beaten), although the candidate is no better than the no-feature anchor there.
  - Power/effect: only corporate_credit_rating promotes (SR and FS) in 11/20 seeds, median relative cluster gain vs
    anchor 23%. nba: the candidate beats the anchor by 6.5% in Brier (cluster average .232 vs .248) but FS 0/20 — with
    the loss bound L = 1 for Brier, per-group Z is ~.016, too small for 141 validation groups (bounded-loss betting
    power limit). us_crime: FS 3/20 but SR 0/20 (23 V groups). parkinsons: the candidate is worse than the anchor
    across subjects (69 vs 56) — correctly never promoted.
- Gate: 1 (4 tasks evaluable) yes; 2 (no false FS) yes; 3 (no harm) yes; 4 (>= 2 tasks with practical effect) no.
  **Verdict: INCONCLUSIVE** (validity holds, power does not).
- Consequence: A6 fresh confirmation is NOT run (it needs a W2 PASS; we do not lower the bar). The power limit
  comes from the conservative loss bound (L = 1 for Brier, 2 var(y_S) for squared error). A follow-up would need a
  new dev protocol (e.g. a predeclared tighter bound such as the S-quantile of losses, with clipping) — proposed,
  not run; owner decision.
- Compute: ~3 min CPU locally.

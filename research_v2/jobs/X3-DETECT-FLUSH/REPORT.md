# X3-DETECT-FLUSH — dev report (13-12)

- Hypothesis: replay + a drift detector that flushes the replay buffer (DF) beats plain replay (B3) on drifting
  streams, costs nothing without drift, and beats always-forgetting.
- Protocol: protocol.md (locked; S0 smoke on T03 seed 0). D11-S stream generator unchanged, 5 new seeds.
- Cases run: 5 streams x 5 seeds x 6 arms = 150 units, 0 failures, ~5 min on 2 workers. Skipped: none.
- Results (X3_TABLES.md; cumulative prequential logloss, DF − B3 paired 95% CI):
  T01 +.009 (worse), T02 +.006 (n.s.), T03 +.016 (worse: recurring concept — flushing discards the concept that
  returns), T04 −.045 (better, all 5 seeds; DF-oracle −.052), T05 +.003 (ratio 1.006 ≤ 1.01).
  Detector: catches the true changes (phases 4, 7, 8) on T02–T04 in every seed; 5 false alarms over 25 runs.
  DF beats DF-always in 4/4 drift streams (detection beats blind forgetting).
- Gate: DF < B3 in only 1/4 drift streams. **Verdict: FAIL.**
- What stands: flushing helps only for non-recurring concept change (T04; same pattern as D11 +9.1%); with
  recurring concepts or covariate/class-incremental drift, keeping the replay buffer is better. A detector that
  can also restore old data/versions (D11 ledger idea) would be the next question — not registered.
- Real-data confirmation not run (needs PASS).

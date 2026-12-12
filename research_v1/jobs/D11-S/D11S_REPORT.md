# D11-S — decision report (runbook §18)

Protocol locked at 6b9c63b before the full run. Tables: `D11_TABLES.md`; raw: `raw/full.jsonl` (135 units, 0 failures).
Effects are relative reductions of cumulative prequential logloss (positive = M1 better), mean over 3 seeds with
t-intervals (2 df, indicative only).

1. **Hypothesis.** Versioned updates with evidence-based adoption and evidence-triggered rollback (plus a drift
   detector that flushes the replay buffer) reduce cumulative loss or forgetting in at least two stream regimes,
   without false rollbacks.
2. **Cases run.** D11-T01…T05 × 3 seeds × 9 arms (B0–B3, M1, 4 ablations). None skipped. Synthetic streams only.
3. **Identical splits.** Yes: the same phases, seeds, holdout masks and base learner for every arm, on one platform.
4. **Primary effect** (vs the best of B0–B3): T01 −2.3 % vs B1; T02 −4.4 % vs B1; T03 −3.5 % vs B3;
   **T04 +6.3 % vs B3**; T05 (no drift) −2.7 % vs B1.
5. **Intervals.** T04 +6.3 % [+2.2, +10.3] (all 3 seeds positive); T01 −2.3 % [−3.3, −1.4]; T02 −4.4 % [−12.2, +3.5];
   T03 −3.5 % [−5.7, −1.2]. Detector and rollback tests use Bonferroni α = 0.05/9 per stream.
6. **Stress tests.** No-drift control: 0 false rollbacks (limit 1). Highest rollback count in any stream: 1 (no
   oscillation). However, on T05 M1 costs 2.7 % [2.3, 3.2] vs full retraining, because it trains on 80 % of each
   phase plus a 2,000-row buffer. Recurring concept (T03): a rollback fired in 1 of 3 seeds, too rarely to help.
7. **Mechanism (ablations).** The T04 gain comes from the **drift detector**, which flushes stale replay: without
   it, loss is 9.1 % [2.9, 15.3] higher. Rollback contributes nothing: M1-noRollback is identical on T04, and on T03
   M1 is +0.4 % [−1.5, 2.4] better than M1-noRollback, which is not distinguishable from zero. Replay: +3.3 % [−2.1, 8.7] on T04, not
   distinguishable from zero. Evidence-based vs fixed adoption threshold: no material difference.
8. **Strongest negative.** The defining component of the direction, reversible rollback, was almost never
   triggered and never changed the result. M1 also forgets more than plain replay on the concept-drift streams
   (forgetting T03 +0.238 vs +0.110 for B3; T04 +0.542 vs +0.224). That is expected when old concepts are
   deliberately discarded, but it means the forgetting criterion is not met anywhere.
9. **Failure type.** Scientific result; no implementation failure (all units ran; ablation behaviour is consistent).
10. **Registered gate.** One regime (T04) meets the rule, but two are required; the limits hold; simpler baselines are
    not better on all four drift regimes. **Verdict: INCONCLUSIVE → D11-D is not launched.**
11. (no pass) If reopened, the most efficient next test is a recurring-concept stream with longer phases and
    a deeper rollback ledger (rollback to any earlier version, not only the previous one), to see whether
    reversibility can matter at all. This needs a new registered protocol.
12. **Stopped descendants.** Within D11 only: one-step rollback as the main mechanism. The detector-plus-flush
    component overlaps with D06's concept-restart result (D06-G05 +3.5 %); both are inconclusive.

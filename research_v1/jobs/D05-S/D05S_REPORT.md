# D05-S — decision report (runbook §18)

Protocol locked at 1ba2bb7. Tables: `D05_TABLES.md`; raw: `raw/full.jsonl` (126 units, 0 failures, local 4 vCPU).
Effects are relative worst-environment loss reductions (positive = M1 better), mean of 3 seeds/reps, t-intervals (2 df).

1. **Hypothesis.** Removing features whose relation to y is heterogeneous across training environments (slope
   F-test) yields an invariant predictor with ≥ 5 % lower worst-environment loss on multiple datasets.
2. **Cases run.** T01, T02, T03 (synthetic), T04a eucalyptus (sites), T04b moneyball (teams), T05 wind_ireland
   (365-day blocks) × 3 seeds × 7 arms. None skipped. B3 = IRMv1 and B2 = Group-DRO ran everywhere (their
   assumptions only partly hold on the real tasks).
3. **Identical splits.** Yes: identical environments, splits and seeds across arms; one platform.
4. **Primary effect** (vs the best of B0–B3): T01 −38.4 %; T02 −6.0 %; T04a −9.7 %; T04b −7.2 %; T05 −2.6 %.
   Failure-boundary case T03 (not gated): +27.8 %.
5. **Intervals.** T01 [−71.3, −5.6]; T02 [−195.5, +183.5]; T04a [−53.0, +33.7]; T04b [−13.6, −0.7];
   T05 [−26.6, +21.5]; T03 [+21.2, +34.3]. No case meets the ≥ 5 % / all-seeds / ≤ 2 % average-degradation rule.
6. **Stress.** Group-held-out (T04a, T04b) and temporal (T05) real tasks: M1 worse than the best baseline on worst-group
   and average loss. Rare-class stress does not apply.
7. **Mechanism (ablations).** The marginal-slope test is too weak to find the spurious feature. For the spurious
   feature x_s, the slope of y on x_s is nearly the same in every environment (≈ s/(s² + 1) for s = 1.5, 1.2, 0.9),
   so it was removed in only 2/3 seeds on T01 and 1/3 on T02. When it was removed, the gain over LightGBM was
   large: T02 seed 2 +87.7 %, mean M1 vs B1 +29.2 % [−96.6, 155.1]. Environment labels matter only on T03:
   M1 vs M1-noEnv +26.8 % [18.0, 35.6], by removing the drifting x2 and the correlated x1. One-environment
   training is the worst arm on every case.
8. **Strongest negative.** The screening learner loses to plain ERM/Group-DRO MLPs on both shortcut cases (T01, T02)
   and to the baselines on all three real tasks. On moneyball it removes features that carry signal (+10.6 % average loss).
9. **Failure type.** Scientific negative for this M1 design: the invariance test cannot detect the shortcut
   structure it targets. This is not an implementation failure; the code ran as specified.
10. **Registered gate.** No dataset meets the rule, so improvement on ≤ 1 dataset → **FAIL**.
11. (no pass)
12. **Stopped descendants (D05 only).** Marginal slope-heterogeneity screening as the invariance mechanism. The T03
    observation (environment labels help when a mechanism drifts) is noted, but it is not gated and would need its own
    protocol. Other D05 mechanisms (conditional invariance tests, ICP with conditional tests) are not tested here
    and are not stopped by this result.

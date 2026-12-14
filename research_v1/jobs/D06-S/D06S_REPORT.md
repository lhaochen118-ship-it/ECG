# D06-S — decision report (runbook §18)

Protocol locked at cb4ebc6 before the full run. Tables: `D06_TABLES.md`; raw: `raw/full.jsonl` (180 units, 0 failures).
Effects below are relative reductions of cumulative prequential logloss (positive = M1 better), mean over 3 stream
seeds with a t-interval (2 df), so the intervals are wide and indicative only.

1. **Hypothesis.** A shift-type-aware learner (separate covariate / label / concept tests; density-ratio weighting
   for covariate shift; prior correction for label shift; regime restart for concept drift; Platt recalibration)
   lowers cumulative prequential loss by ≥ 5 % in some shift family without false alarms or calibration loss.
2. **Cases run.** All six generators D06-G01…G06 × 3 seeds × 10 arms (B0–B3, M1, C1 oracle, 4 ablations). None
   skipped. Synthetic binary streams only (no real-data streams in the screen).
3. **Identical splits.** Yes: every arm sees the same stream blocks, seeds and base learner (LightGBM, 1 thread, same
   platform).
4. **Primary effect** (vs the best deployable baseline per generator):
   G01 −0.3 % vs B1; G02 −2.6 % vs B1; G03 −2.0 % vs B1; G04 −6.1 % vs B2; **G05 +3.5 % vs B2**; G06 +0.8 % vs B2.
5. **Intervals / multiplicity.** G05 +3.5 % [+1.2, +5.8]; G06 +0.8 % [−2.8, +4.5]; G04 −6.1 % [−7.9, −4.2];
   G02 −2.6 % [−3.8, −1.3]; G03 −2.0 % [−2.8, −1.1]. Detector tests were Bonferroni-corrected at 0.05/(9·3); the
   gate itself needs ≥ 5 % with sign agreement in all seeds, so no further correction was applied.
6. **Stress tests.** No-shift control: 0 false alarms over 27 block-tests per type (limit 1), loss within 0.3 % of
   B1, ECE within the bound everywhere (M1 − B1 ≤ +0.004). Group and rare-class stress do not apply to these streams.
7. **Mechanism (ablations).** The regime restart on concept alarms carries the concept-drift effect: without
   detection (M1-noDet), loss on G05 is 18.3 % [17.5, 19.0] higher than M1. Density-ratio weighting **hurts** under
   covariate shift: M1-noDR is 1.9 % [1.1, 2.6] better than M1 on G02. Recalibration helps under covariate shift
   (removing it is 5.9 % worse on G02, interval crosses 0) but **hurts badly under label shift**. On G04, M1-noRecal
   is 8.4 % [7.6, 9.1] better than M1 and 2.8 % better than B2: Platt is fitted on the regime holdout, which is
   mostly pre-shift data, so it undoes the prior correction.
8. **Strongest negative.** The type tests cannot tell covariate shift from label shift. Under covariate shift the
   label test also fires (P(Y) changes too), and under label shift the covariate test also fires (alarm type "XY"
   in every shifted block of G02, G03 and G04). Under covariate shift, plain expanding retraining (B1) beats every
   adaptive arm, oracle included (the oracle equals B1 there).
9. **Failure type.** Scientific negative for the covariate and label families. The label-family loss is partly a
   design flaw (recalibration data mismatched to the corrected prior); the screen ran correctly, so it is not an
   implementation failure. Concept family: inconclusive (a real but small gain).
10. **Registered gate.** Covariate: FAIL (M1 worse than B1). Label: FAIL (M1 worse than B1). Concept: INCONCLUSIVE
    (+3.5 %, below 5 %). **Screen verdict: INCONCLUSIVE, not PASS → D06-D is not launched.**
11. (no pass) If D06 is reopened, the most informative single experiment is a label-shift stream with the
    recalibration set matched to the corrected prior, under a newly registered protocol (no re-reading of these
    results as confirmation).
12. **Stopped descendants.** Within D06 only: density-ratio-weighted covariate adaptation (it hurt) and
    marginal-test-based shift-type identification (it cannot tell X-shift from Y-shift). The concept-restart
    component is not stopped; it stays inconclusive.

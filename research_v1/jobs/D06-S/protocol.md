# D06-S protocol — shift-aware online adaptation (LOCKED before the full run)

Runbook §9 / master plan D06. Code: `sim_d06.py` (same commit). Synthetic binary-classification streams only
(screen); no real data are used, so no partition is touched.

## Streams (10 chronological blocks × 2,000 rows, d = 10, x ~ N(μ_t, I))
| ID | construction |
|---|---|
| G01 no shift | μ_t = 0, concept f0, prior from f0 |
| G02 covariate abrupt | μ_t = (1.5, 1.5, 0, …) for t ≥ 6; P(Y|X) = f0 |
| G03 covariate gradual | μ_t = s_t·(1.5, 1.5, 0, …), s = 0, 0, 0, .25, .5, .75, 1, 1, 1, 1 |
| G04 label shift | y ~ Bern(π_t), π = 0.5 (t ≤ 5), 0.15 (t ≥ 6); x | y ~ N(±0.6·(1,1,1,0,…), I) stable |
| G05 concept abrupt | logit f0 → f1 at t = 6 |
| G06 concept gradual | logit (1 − a_t) f0 + a_t f1, a = s_t above |
f0(x) = 1.5(x1 + 0.8 x2 − 0.5 x3 x4 + sin(2 x5)); f1(x) = 1.5(−x1 + 0.8 x2 + 0.5 x3 x4 + x6).

Protocol of the stream: model trained on block 1; for t = 2…10 predict block t, then labels of block t are revealed
and the arm may update before block t + 1. Base learner for every arm: LightGBM (200 trees, lr 0.05, 15 leaves,
1 thread, seeded), identical across arms.

## Arms
- **B0 static**: block-1 model forever.
- **B1 periodic full retraining**: retrain on all labelled data after every block (period 1, strongest periodic arm).
- **B2 online update, no detection**: retrain on a sliding window of the last 2 labelled blocks after every block.
- **B3 detector + update**: one-sided z-test of block-t logloss vs the model's 20 % holdout logloss
  (α = 0.05/9); alarm → retrain on block t only and start a new regime; no alarm → keep the model.
- **M1 shift-type-aware + recalibration**: regime data R (starts = block 1; 20 % of R held out as H).
  After block t: (a) covariate test: cross-fitted domain classifier R-vs-block-t, Mann–Whitney AUC test;
  (b) label test: two-proportion z-test of y-rate in block t vs R; (c) concept test: block-t logloss (after
  prior correction if (b) alarms) vs density-ratio-weighted logloss on H (weights clipped at 10, ESS-based z-test).
  Each test at α = 0.05/(9·3). Actions: concept alarm → R = block t (new regime); else covariate alarm → retrain on
  R ∪ block t with density-ratio weights towards block t (clip 10); else R ∪= block t, retrain. Label alarm (without
  concept alarm) → prior correction with π̂ = y-rate of block t. Recalibration: Platt scaling of the logit fitted on
  the regime holdout H (out-of-sample for the current model; it contains 20 % of the latest block), applied to the next
  block. (Smoke finding, fixed before lock: fitting Platt on the latest block, which the model was just trained on,
  is in-sample and miscalibrates.)
- **C1 oracle** (diagnostic only, not deployable): knows type and change blocks; no-shift/covariate → expanding;
  label → prior correction with the y-rate of the latest labelled block from t ≥ 6; concept → retrain on post-change
  data only (during gradual drift: latest block only).
- Ablations of M1: **M1-noDet** (no tests: always expanding + DR weights towards latest block + prior correction +
  recalibration), **M1-noDR** (covariate alarm → plain expanding), **M1-noRecal**, **M1-abrupt** (tests compare
  block t with block t − 1 only instead of the regime R).

## Metrics
Primary: cumulative prequential logloss = mean over blocks 2–10 (18,000 rows). Secondary: detection delay
(blocks from first changed block to first alarm), false alarms (any alarm on G01; alarms before the change),
mean ECE (15 bins) per block, effective sample size of weights, update/regime count, per-block loss curves.

## Registered bounds and gate (3 stream seeds per generator: 0, 1, 2 + 50,000,000)
- False alarms: M1 total alarms on G01 ≤ 1 over the 3 seeds (27 block-tests per type).
- Calibration: mean ECE of M1 ≤ mean ECE of B1 + 0.02 on every generator.
- **PASS:** for at least one shift family (G02/G03, G04, G05/G06), M1 mean cumulative logloss is ≥ 5 % lower than
  the best deployable baseline among B0–B3 (best chosen per generator, i.e. the hardest comparator), in all 3 seeds
  the sign agrees, and both bounds hold.
- **FAIL:** M1 worse than B0 or B1 on its claimed family, or bounds violated on G01.
- Otherwise **INCONCLUSIVE**. Screening only: no claims beyond these synthetic streams.

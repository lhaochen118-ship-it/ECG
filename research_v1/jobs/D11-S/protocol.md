# D11-S protocol — reversible continual learning (LOCKED before the full run)

Runbook §14. Code: `sim_d11.py` (same commit). Synthetic streams only; no real data.

## Streams (10 phases × 2,000 rows, d = 10; phase boundaries fixed across methods; seeds 60,000,000 + {0,1,2})
| ID | construction |
|---|---|
| T01 class-incremental | 4 classes, Gaussian class means (3·e_k on dims 1–4 plus a shared nonlinear term); classes {0,1} in phases 1–3, {0,1,2} in 4–6, {0,1,2,3} in 7–10 (uniform over present classes) |
| T02 covariate drift | D06 f0 concept; μ shifts by (1.5, 1.5, 0, …) at phase 4 and by (−1.5, 1.5, 0, …) at phase 7 |
| T03 concept drift | f0 → f1 at phase 4 → f0 at phase 7 (recurring concept: rollback/replay can help) |
| T04 abrupt + gradual | f0 → f1 abrupt at phase 4; f1 → f2 gradual over phases 7–9 (a = .33, .67, 1) |
| T05 no drift | f0 throughout |
f0, f1 as in D06; f2(x) = 1.5(x1 − x2 + 0.5 x3 x4 − x6).

Prequential protocol: train on phase 1; for t = 2…10 predict phase t, then reveal its labels and update.
Base learner for every arm: LightGBM (200 trees, lr 0.05, 15 leaves, 1 thread, seeded). Multiclass probabilities
are mapped to the 4 global classes; unseen classes get 1e-3 before renormalisation (same for all arms).

## Arms
- **B0 static** (phase-1 model). **B1 periodic full retraining** (all data, every phase).
- **B2 online update**: sliding window of the last 2 phases.
- **B3 replay**: train on the current phase + a reservoir replay buffer of 2,000 past rows (seeded).
- **M1 reversible versioned update with evidence-triggered rollback**: a ledger of versions.
  After phase t is labelled: (1) *rollback check*: paired one-sided z-test on phase-t rows of loss(active) −
  loss(previous active); if the previous version is better at α = 0.05/9 → rollback (active := previous).
  (2) *drift detector*: one-sided z-test of phase-t loss of the active model vs its holdout loss (α = 0.05/9);
  alarm → flush the replay buffer. (3) *candidate*: train on 80 % of phase t + replay buffer; (4) *evidence-based
  adoption*: adopt if the paired loss improvement over the active model on the 20 % phase-t holdout has one-sided
  p < 0.10; the replaced version stays in the ledger. (5) reservoir-update the buffer with phase t.
- Ablations: **M1-noRollback**, **M1-noDetector** (never flush), **M1-noReplay** (candidate = current phase only),
  **M1-fixedThr** (adopt if mean holdout improvement > 0.01 nats, no test).

## Metrics
Primary: cumulative prequential logloss (mean over phases 2–10). Secondary: forgetting = mean over phases k of
[loss of the final model on fresh data from phase k's distribution − loss on it right after phase k]
(2,000 fresh rows per phase, never used for training or decisions), detection delay, rollbacks, false rollbacks
(any rollback on T05), adoptions, ledger size, recovery (loss in the phase after a rollback).

## Registered limits and gate (3 seeds)
- False rollback: ≤ 1 rollback in total on T05 over the 3 seeds. Oscillation: no stream with ≥ 3 rollbacks.
- **PASS:** in ≥ 2 distinct stream regimes (T01–T04), M1 mean cumulative logloss ≥ 2 % below the best of B0–B3 (or
  forgetting ≥ 10 % lower than B3 with cumulative loss not worse than B3 by > 1 %), sign consistent in all 3 seeds,
  and the limits hold.
- **FAIL:** limits violated, or a simpler baseline (B1/B2/B3) is better than M1 on all four drift regimes.
- Otherwise **INCONCLUSIVE**. Screening only.

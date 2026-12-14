# STATE_V2 — Blueprint V2.1 execution state (read this first after a context reset)

Owner request 13-12 (~07:00 UTC): run Blueprint V2.1 (research_v2/plan/), run the directions proposed at the end
of research_v1 (mapped below), add a batch-size fallback for neural training, report after each job, ask for more
Kaggle accounts if needed (blueprint: only after measured S1 wall-time).

## Environment
- Local container: 4 vCPU, 15 GB, Python 3.13; packages pinned to research_v1/environment.lock (reinstall after a
  container restart: numpy 2.5.5, scipy 1.18.1, scikit-learn 1.10.0, lightgbm 4.7.0, pandas 3.1.2, pyarrow 26.0.1,
  torch 2.15.0+cpu from download.pytorch.org, kaggle CLI). Network adds arxiv/openreview/pmlr/neurips (13-12).
- Kaggle: research_v1/ops/kpush.py (bundle now includes research_v2/lib, research_v2/jobs). Secrets in scratchpad.

## Shared code (research_v2/lib)
eproc.py (grid = D10 mixture, fixed, aGRAPA, ONS, EB-CS, seqfix; vectorised; tests/test_eproc.py),
groupsim.py (grouped regression data + learners for A1/A4), bsfallback.py (batch-size fallback ladder full→8192→…→
512→500→450→…→32, OOM-only), mim.py (M1-ms R0 bit-identical to D04-C + variants R1–R4), sdr.py (OPG/MAVE/RMAVE/
SMAVE, subagent-written, tests/test_sdr.py), report.py.

## Jobs (protocol locked by commit before each run)
| job | status | verdict |
|---|---|---|
| R0-REPRO | D10 4000/4000 bit-identical; D04 Kaggle e09 640/640 exact (duplicate e12 ran late, unused); local probe .6% | PASS |
| R0-PRIOR | NOVELTY_MATRIX.md v2 (arXiv full texts) | PASS, novelty_low (no novelty claims for A/B/C mechanisms) |
| A1 | S1, S2 PASS (convex-mixture reference misreads 41–54% at G=200) | PASS (S2) |
| A2 | S1, S2 PASS (tags participant_test_low_power, S5_failure_not_shown) | PASS (S2) |
| A3 | S1, S2, S3 PASS (aGRAPA vs grid +32..58 pp) | PASS (S3) |
| A4 | S1, S2 PASS (tag uninformative_nulls) | PASS (S2) |
| C1 | S1, S2 PASS (D10 invalid under dependence) | PASS |
| C2 | PASS (counterexample + routes 1–2) | PASS |
| C3 (W2) | real temporal: D10 59% false alarms on electricity; route 2 calibrated but beats block on 1/4 tasks | FAIL → C4 pruned |
| A5 (W2) | 4 new grouped OpenML dev sets; 0/80 false FS, incumbent-only promotes 40/80 xnull; effect on 1/4 tasks | INCONCLUSIVE → A6 not run |
| B1 | 240 units local; only Huber helps (contam .71) | FAIL → B3/B4 pruned |
| B2 | 240 units local; R0 MSE .46x best SDR baseline (SMAVE) under contamination | PASS (B3 still pruned: B1 FAIL) |
| X1-D03R | side: M2 < B0 7/8, beats LGB in all 8 cells; runtime 3.26x > 3x | FAIL (runtime) |
| X2-TFM-RECENCY | side: TabPFN recency context (Kaggle RTX e11); R1(2500)<B0 2/4 (bike −37%, wind −5%; electricity, news worse) | FAIL |
| X3-DETECT-FLUSH | side: DF < replay only on T04 (non-recurring concept change) | FAIL |
| W2/W3 | A5 INCONCLUSIVE, B pruned, C3 FAIL → no W3 job permitted | — |

## Proposed-direction mapping (research_v1 §7)
D10-D power → A3; D04 robustness → B1; D04-C2 → B1/B2 non-Gaussian regimes; D10 as default when groups exist →
NOT done (blueprint forbids production-default changes; A-track evidence first); D01/D07/D03-R/TFM-recency/
detector+flush → side track after V2.1 W1 (needs protocols with hypothesis + kill criterion).

## Deviations
- Commits/pushes go to the research branch only (README.md explains); package text says "no push without approval".
- A/C S1 started before the D04 half of R0-REPRO finished (README.md).
- A1 S0 design calibration of the positive control; B1 S0 fix of R4 (spectral norm 1 → cap 4) — both in protocols.
- 13-12 ~10:05: deleted own QUEUED duplicate kernels ecg-v2-b1 (e08), ecg-v2-b2 (e10) — local runs finished first —
  and ecg-v2-x2-recency (e13, account lacks the offline-asset datasets). CLAUDE.md allows cancelling queued ecg-* kernels.
| A5b-TIGHT-BOUND | follow-up A5: S-only tight loss bound; xnull false FS 40/80 (clipping changes estimand) | FAIL |
| X1b-D03R-CHEAP | follow-up X1: M2 800 rows/50 steps; M2<B0 8/8, −13.1% RMSE, runtime 1.10x | PASS |
| X3b-DETECT-RESTORE | follow-up X3: detect + ledger restore; DR<B3 1/4 (T04 −6%), T01–T03 +0.9–2.3% worse | FAIL |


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
| R0-REPRO | D10 half: 4000/4000 bit-identical (local). D04 half: Kaggle RTX kernels ecg-r0-d04repro on e09 + e12 QUEUED (since ~08:20); local probe 8/8 done, max rel risk diff .6% (descriptive) | pending |
| R0-PRIOR | NOVELTY_MATRIX.md v2 (arXiv full texts) | PASS, novelty_low (no novelty claims for A/B/C mechanisms) |
| A1 | S1 PASS; S2 queued (scratchpad/run_a_s2.sh) | S1 PASS |
| A2 | S1 PASS (tags participant_test_low_power, S5_failure_not_shown); S2 running | S1 PASS |
| A3 | S1, S2, S3 PASS (aGRAPA vs grid +32..58 pp) | PASS (S3) |
| A4 | S1 PASS (tag uninformative_nulls); S2 queued | S1 PASS |
| C1 | S1, S2 PASS (D10 invalid under dependence) | PASS |
| C2 | PASS (counterexample + routes 1–2) | PASS |
| C3 (W2) | real temporal: D10 59% false alarms on electricity; route 2 calibrated but beats block on 1/4 tasks | FAIL → C4 pruned |
| B1, B2 | code + protocols locked; waiting for D04 half of R0-REPRO | pending |
| W2/W3 | gated | — |

## Proposed-direction mapping (research_v1 §7)
D10-D power → A3; D04 robustness → B1; D04-C2 → B1/B2 non-Gaussian regimes; D10 as default when groups exist →
NOT done (blueprint forbids production-default changes; A-track evidence first); D01/D07/D03-R/TFM-recency/
detector+flush → side track after V2.1 W1 (needs protocols with hypothesis + kill criterion).

## Deviations
- Commits/pushes go to the research branch only (README.md explains); package text says "no push without approval".
- A/C S1 started before the D04 half of R0-REPRO finished (README.md).
- A1 S0 design calibration of the positive control; B1 S0 fix of R4 (spectral norm 1 → cap 4) — both in protocols.

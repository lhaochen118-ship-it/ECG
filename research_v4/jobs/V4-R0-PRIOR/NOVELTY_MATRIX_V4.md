# V4-R0-PRIOR — novelty matrix V4 (delta over research_v3/jobs/R0-PRIOR-UPDATE/NOVELTY_MATRIX_V3.md)
Searches 2026-12-14 (web). chk: A = abstract/PDF page seen, S = secondary/search snippet, NV = not verified.

## New references
| tag | reference | chk |
|---|---|---|
| SCST | Hines & Hines, "ScoreStop: Gradient-based early stopping using functional score tests", arXiv 2606.02740 (ICML 2026). Held-out score test per boosting step on the next base-learner direction; asymptotic; authors list *anytime-valid variants* as future work | A (abstract + listing) |
| LTT | Angelopoulos, Bates, Candès, Jordan, Lei, "Learn then Test", arXiv 2110.01052 — risk control by multiple testing on calibration data | A |
| aLTT | Adaptive Learn-then-Test, arXiv 2409.15844 — e-process version of LTT | A |
| PPC | Choi, "Anytime-Valid Evidence for Prespecified Predictive Corrections", arXiv 2608.08174 (2026): corrected-to-source likelihood ratio is a conditional e-value; e-process; covers mean/variance corrections, label shift | A (abstract) |
| LSC | "Anytime-Valid Confirmation of Label-Shift Corrections", arXiv 2606.14028 (ICML 2026) | A (abstract) |
| DRIFT | "What Changed? Drift Detection with Real, Virtual, and Incomparable Diagnosis", arXiv 2609.27865: betting e-processes on loss-difference increments | S |
| RPT | Shah & Bühlmann, Residual prediction tests, JRSS-B 2018; Janková, Shah, Bühlmann, Samworth, GoF for high-dim GLMs, JRSS-B 2020: ML fit on residuals to test misspecification (asymptotic) | A |
| GA2M | Lou et al., KDD 2013: residual-based greedy pairwise interaction search (EBM) | A |
| FP-H | Friedman & Popescu H-statistic for interactions | S |
| EBH | Wang & Ramdas, e-BH (FDR with e-values), JRSS-B 2022; e-value merging by averaging (Vovk & Wang 2021) | S |
| MCB | Multicalibration boosting with certified stopping, arXiv 2605.24364 | S |

## Track E — CRB (certified residual on LightGBM)
| mechanism | closest prior art | verdict |
|---|---|---|
| Held-out test that the next boosting direction still lowers risk, as a stopping rule | **SCST** (asymptotic score test, no anytime validity), boosting early stopping on validation (classical) | **very close**; SCST is a mandatory baseline in E3 (amendment A1 below) |
| Certify on held-out data that a selected configuration meets a risk bound | LTT / aLTT | close in spirit (risk threshold, not improvement over a reference path) |
| Anytime-valid, finite-sample, α-bounded "never worse than base" for a *learned* residual path on a black-box base | none found (SCST lists it as future work; PPC needs prespecified corrections) | **candidate contribution** (moderate): the guarantee + black-box base + path selection without y_V |
| OOF residual proposals, families CONST/LIN/SHAPE/PAIR | EGC (this repo), GA2M | engineering |

## Extensions
| idea | closest prior art | verdict |
|---|---|---|
| F1 cross-fit certification by averaging e-values | Vovk & Wang e-merging; cross-fitting (DML) | direct corollary; value is empirical (data efficiency) |
| F2 certified model audit with e-BH | RPT (single global asymptotic test), GA2M/H-stat (no error control), EBH | **candidate** (moderate): per-structure e-values + FDR for "what the base misses"; must beat RPT power at equal level |
| F3 online correction under drift | **PPC**, LSC (prespecified corrections), DRIFT (detection only) | **close**; contribution only if corrections are *learned online* (predictable) and still anytime-valid — narrower than planned; keep as S1 only |
| F4 classification (log-loss) | PPC (likelihood-ratio e-values), LTT | direct extension |
| F5 certified memory/base selection | LTT, model selection by validation | engineering |
| F6 TabPFN base | none specific | empirical |

## Amendments to PLAN_V4 (adopted before any V4 run)
- A1: E3 adds arm **SCST** (ScoreStop-style stopping on V, our reimplementation from the paper: score statistic on
  the next LGB residual direction, fixed threshold from the paper) — compares asymptotic vs anytime-valid certification.
- A2: F2 baseline = RPT (residual random-forest test) at the same α.
- A3: F3 downgraded: novelty only for online-learned corrections; prespecified corrections are prior art (PPC).

## Verdict
PASS. Novelty: low–moderate. Best candidates: E (anytime-valid improvement certificate for black-box base; gap stated
as future work by SCST) and F2 (certified audit with e-BH). Do not claim e-processes, early stopping, e-merging,
or residual tests as new.

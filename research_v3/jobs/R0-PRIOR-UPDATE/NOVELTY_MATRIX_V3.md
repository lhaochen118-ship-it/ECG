# R0-PRIOR-UPDATE — novelty matrix V3 (delta over research_v2/jobs/R0-PRIOR/NOVELTY_MATRIX.md)

Only additions/changes for the three V3 tracks; references already in the V2 matrix are cited by tag.
chk: A = abstract/PDF seen, S = secondary source, NV = not verified.

## New references
| tag | reference | chk |
|---|---|---|
| RW06 | Rasmussen & Williams, GPs for ML (2006) ch. 5: ARD length scales by type-II ML (evidence maximisation) | S |
| MK | MacKay 1994/1996; Neal 1996 — Automatic Relevance Determination | S |
| ARD-26 | "Sparsity by default: theory and practice of ARD in GP regression for variable selection", arXiv 2609.33550 (2026) | A (abstract) |
| TSK-26 | Darges et al., "A weighted kernel method for approximation that adapts to learned multivariable structure", arXiv 2609.16606 (Sep 2026): per-input weights in weighted ANOVA kernels, learned | A (abstract) |
| MLKR | Weinberger & Tesauro, Metric learning for kernel regression, AISTATS 2007 | NV |
| RFM | Radhakrishnan et al., Recursive Feature Machines (Science 2024) — AGOP-learned Mahalanobis metric for kernel machines (V2 tag) | A |
| NYS/RFF | Williams & Seeger 2001 (Nyström); Rahimi & Recht 2007 (RFF); Rudi et al. FALKON 2017 | S |
| CAT-CS | Wang & Ramdas, Catoni-style CS for heavy-tailed mean estimation, SPA 2023 (arXiv 2202.01250; v6 adds p-th moments 1<p<2) | A |
| SN-TS | Anytime-valid inference for time series via self-normalization, arXiv 2611.26536 (asymptotic) | A (abstract) |
| HRMS, WSR, LIN-C, CONJ, KAH, KAH-D | as in V2 matrix | — |

## Track D — ARD memory & EGC
| mechanism | closest prior art | verdict |
|---|---|---|
| ARD length scales by GP marginal likelihood, then kernel ridge (M1, M2) | RW06 ch.5, MK, ARD-26 | **identical / textbook** — engineering only |
| Subsample + few Adam steps for the ARD fit (M2 budget) | standard practice (GPyTorch-style) | engineering only |
| Learned input weighting/metric for kernel regression | MLKR, RFM (AGOP), TSK-26 | close prior art; **RFM/AGOP metric is a missing baseline** for any "learned geometry" claim (recommend adding at D4 via amendment, CPU-cheap) |
| Nyström / RFF scale-up (D5) | NYS/RFF, FALKON | engineering only |
| EGC residual certification on top of ARD memory (F + certified G; y_V-free proposal; e-value gate) | stacking/residual boosting (general); EGC v2 itself is this repo's | **only candidate for novelty** in D, and only if D3 shows certified residual gain with null/redundant false-consolidation ≤ α (upper CI) |

## Track A — participant-average CS
| mechanism | closest prior art | verdict |
|---|---|---|
| Test ΔP ≤ c via U_g(c) = S_g − cN_g, bounded N ≤ Nmax (P-ep) | WSR betting on bounded increments | direct application |
| Empirical-Bernstein CS on U_g | HRMS (EB CS), WSR | direct application |
| Catoni-style CS on U_g with known variance bound | CAT-CS | direct application (needs a *known* variance/moment bound on U_g(c) for every c tested) |
| Joint CS for (E[S], E[N]) → ratio interval | union bound of two CSs + interval arithmetic | direct corollary; no source found for ratio-specific time-uniform CS (search 2026-12-14) — a *tight* ratio CS (better than union bound, valid for unbounded N with a tail envelope) would be the only theory contribution |
| Participant- vs cluster-average estimand distinction | KAH, KAH-D | known (clinical-trials literature) |
| Cluster-robust anytime-valid linear models | LIN-C, CONJ (asymptotic / Gaussian) | different estimand (linear contrast); cite as related |

## Track B — M1-ms contamination robustness
No change vs V2 matrix: robust MAVE (RMAVE-R), Huber, NN-SDR (KFB, XY24) are prior art. A response-only robustness
claim for M1-ms needs to beat RMAVE/SMAVE and Huber-loss MLP-OPG on Y-only contamination; otherwise engineering.

## Verdict
PASS (novelty_low for D-memory, A-methods, B-mechanisms; one candidate each: D = EGC residual certification over ARD
memory; A = a tight time-uniform ratio CS for unbounded group sizes; B = none until B1 separates Y-only).
Searches (2026-12-14): ratio-of-means CS + cluster participant-average (none found); Catoni CS; ARD/MLKR kernel ridge;
TSK-26.

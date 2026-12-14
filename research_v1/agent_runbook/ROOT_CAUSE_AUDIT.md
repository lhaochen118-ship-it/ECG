
# ECG — Root-Cause Audit

## Executive conclusion
The current EGC v2.0 approach has not demonstrated competitiveness against strong tabular foundation models. The correct next step is not to tune the current RBF kernel indefinitely; it is to test independent mechanisms.

## Root causes

| ID | Root cause | Evidence | Confidence | Next test |
|---|---|---|---|---|
| RC-01 | Isotropic RBF memory is too restrictive | J2.1 loses to TabICLv2 on 17/20; J3.4 26/26 MEM-KERNEL diagnostic | High for limitation; medium for complete explanation | D03 |
| RC-02 | Candidate class misses rotated/high-order structure | Default CONST/LIN/SHAPE/PAIR; J2.7 component precision 0.29–0.40 | High | D04 |
| RC-03 | No demonstrated complementarity with strong TFMs | J2.1c 121/123 zero steps | High for tested IID protocol only | D01/D04/D07 |
| RC-04 | Row-level validation breaks under duplicates/groups | J3.1 duplicate rate 0.175; repeated rows cross S/V | High | D10 |
| RC-05 | Small-cell bootstrap inference is unreliable | `boot_ci` audit: false positives 25%/13%/11% for 3/6/9 cells | High | D10 + Wave 0 |
| RC-06 | Baselines and benchmark are stale | TabPFN-3.5, Kumo, LimiX-2 and BeyondArena postdate earlier comparison | High | G0-C/G0-D |
| RC-07 | Preprocessing does not preserve typed semantics consistently | one-hot in `datasets.py`, ordinal coding in `tabarena.py`; kernel sees numeric matrix | High | G0-D/D03 |
| RC-08 | Certified loss differs from headline metric | Huber certificate, RMSE report | High | Wave 0 protocol |
| RC-09 | Provenance and comparison code have defects | J3.3 version gaps, reducer/key bugs, missing real TFM integration test | High | G0-A |
| RC-10 | Novelty gate is not a useful default | J1.4 extrapolation worsens 2.1–2.9% | High for tested shifts | Keep disabled; test alternatives separately |
| RC-11 | Dense kernel and step cap limit scaling | J2.8x 119 GB at n=50k; some jobs hit max_steps=32 | High | D03/D09 |
| RC-12 | Refit results are not covered by original certificate | refit uses S∪V | High | Separate certified/refit result columns |

## Interpretation safeguards

- J3.7 “0/7” means publication-level claims were not established; it does not mean seven independent hypotheses were conclusively refuted.
- J3.1 duplicates violate the IID premise; this is not a clean counterexample to the theorem under IID assumptions.
- J3.4's MEM-KERNEL label is diagnostic, not a causal proof.
- J2.1c zero-step results show no detected useful correction from the tested candidate library; they do not prove that no residual structure exists.
- A guarantee for Huber risk does not automatically guarantee RMSE improvement.

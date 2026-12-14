# V3.0 status (2026-12-14)
| job | verdict | one line |
|---|---|---|
| R0-REPO-AUDIT | PASS | HEAD 81e58fa; tests 31/31; X1b re-derived; data hash-identical |
| R0-PRIOR-UPDATE | PASS | novelty low; RFM/AGOP missing baseline |
| D1-ARD-REPRO | PASS | 96/96 bit-identical; M2 vs B0 −.142 log |
| D2-ARD-STABILITY | PASS | M2_800_50 chosen; stability flag false |
| D3-ARD-EGC-INTEGRATION | FAIL | perm any-step 2/104 (upper .067); both events helped |
| D3b-ARD-EGC-INTEGRATION | PASS | fresh seeds, harmful-null 0/104; G gain −.089 log vs memory; worse than LGB (+.049) |
| D4-ARD-FRESH-DEV | FAIL | 3/8 cells; qsar harmed 1.08; worse than LGB (+.073) |
| D5-ARD-SCALABILITY | skipped | owner decision 2026-12-14 (D4 failed; D6 blocked) |
| D6-ARD-CONFIRM | pruned | depends on D4 PASS |
| A1-PARTICIPANT-CS | FAIL | valid but no power gain; envelope overstates E[U²] 9–32× |
| A2, A3 | pruned | A1 failed |
| B1-RESPONSE-CONTAM | PASS (R2 only) | no robust-loss baseline |
| B2-M1-MECHANISM | PASS | Huber is the mechanism |
| B3-SEMISYNTH-REAL | FAIL | 0/3 wins; LGB_HUBER strongest; clean 1.165 |
| B4-ROBUST-CONFIRM | pruned | B3 failed |

Paper-claim ledger (supported, with scope):
- EGC certified residual on an ARD memory: safe on null/no-residual units (harmful 0/104, 0/100) and helps where a
  residual exists (D3b, dev tasks only; not confirmed on fresh tasks; not better than LightGBM).
- Huber loss repairs M1-ms under response contamination (B2/B3: R2/R0 .69–.78), but M1-ms is not competitive with
  Huber-loss boosting on real data (B3).
- Negative: ARD memory gain does not transfer to fresh tasks (D4); participant-average CS with known envelope gives
  no power over EB-CS at G ≤ 100 (A1).
V3 closed after W2 (owner, 2026-12-14): D5 skipped; no further V3 jobs.

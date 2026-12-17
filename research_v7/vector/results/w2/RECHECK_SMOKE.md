# W1/W2 decision check with the final optimizer code (2026-12-17)

W1 and W2 were produced with the earlier optimizer: cvxpy warm start on, and ε blocks as DPP parameters. Re-running W2
full (3108 units, about 10 h of CPU) was not justified, so the W2 **smoke** level (267 units) was re-run with the final
code and compared field by field against the stored smoke rows.
- Raw: `raw/recheck_smoke_final_code/`.
- **Decision fields** (per-replicate deploy flags `d`, pooled/vec flags in the J1 cells): 157 200 entries compared,
  **0 changed**.
- Continuous fields (gains, LCBs): max abs diff 5.7e-6.
- W1 smoke with the final code: 28/28 units, 0 failed checks (the stored W1 full was 28/28 PASS).

Together with the W3 full re-run (`results/w3/RECHECK_FINAL_CODE.md`: 0 decision changes), this supports that all stored
VECTOR verdicts are unaffected by the warm-start and constant-data changes. A full W2 re-run is listed as optional in
NEXT_BATCH (Kaggle, about 1 h with 10 kernels).

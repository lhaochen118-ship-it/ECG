# W0-AUDIT — report (C0-01..C0-06)

**Full: C0-01..05 PASS, C0-06 PARTIAL_PASS, W0_GATE PASS.** Raw data: `raw/full/`. Summary and verdict: `summary_full.json` and `verdict_full.json`.

- **C0-01 repository audit.** Protected paths (ecl/, ecl/_reference, V5 locks and results) were not changed versus the audited main head 0b3b08f. 0 fail.
- **C0-02 / C0-03 / C0-04 reference-core tests.** The spec tests pass against `common/saber_reference.py` and the fast implementation: 4, 130 and 100 checks, 0 fail.
- **C0-05 data ledger.** The 8 V5 development tasks are used only in W3 (development). Status of the fresh candidates:
  - **untouched:** superconductivity, physiochemical_protein, grid_stability, cpu_activity.
  - **NOT untouched:** mercedes_benz, allstate_claims (fetched or profiled in research_v1/V3/V4), so they cannot be W4 confirmation tasks.
- **C0-06 novelty matrix.** PARTIAL_PASS. See `../W0/NOVELTY_MATRIX_V6.md`.
  - Claims T8/T9 are dropped because they overlap Certify-or-Refuse.
  - Weighted LTT (Almeida) assumes accurate weights. No duplicate of SABER (support gate + binwise e-process + Lipschitz-ratio κ) was found.

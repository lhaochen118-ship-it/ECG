# W0-AUDIT — protocol (C0-01..C0-06)
Code `research_v6/experiments/w0_audit.py`. Levels use the registry sizes.
- C0-01: record HEAD; `git diff` of protected paths (ecl/, ops/kq.py, research_v5 common/track_*/results/protocol) against the audited
  HEAD 0b3b08f must be empty, and the working tree of those paths must be clean. PASS: 0 differences.
- C0-02: toy job: lock → verify OK; edit protocol → verify FAILS; restore → OK; raw/full exists → lock refuses. PASS: all 4 behave as expected.
- C0-03: H/S/V/U_T^mass/T_eval disjoint by row and by group; for temporal designs H < S < (V,M,T) in time, and V < (M,T) for E3.
  Smoke: 1 synthetic split of 100 rows; screening: 100 synthetic splits; full: 100 synthetic splits + 3 seeds × each design of the 8 real tasks.
- C0-04: same seed → same data hash, plan hash, predictions, certificate state (3 / 100 / 100 pipeline units run twice).
- C0-05: the 8 W3 tasks are V5 development tasks (ledger); report the ledger/licence status of the W4 candidates; no V5 development task may be
  called fresh confirmation.
- C0-06: NOVELTY_MATRIX_V6.md exists with its verdict (PARTIAL PASS: appendices not fully read; T8/T9 dropped).
Verdict: PASS iff n_fail = 0 and no failed unit (C0-06: recorded as PARTIAL).

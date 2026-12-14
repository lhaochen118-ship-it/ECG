# D3b-ARD-EGC-INTEGRATION — REPORT (S1 re-run, fresh seeds 76,000,000)
Verdict: **PASS** (locked D3b gate). 248/248 units ROW, 0 failures; Kaggle CPU e14, 2 shards, ~27 min.
- (1) median F+G / F over real units 1.000. (2) gain: bike_sharing_dc .923, diamonds .803 (2/4 tasks ≤ .98);
  positive control .953 (n=500), .746 (n=2000).
- (3) perm harmful consolidation 0/104 (Wilson upper .036). Reported: perm any certified step 1/104 (Wilson upper
  .052 — the ORIGINAL D3 null would still fail narrowly, as in D3: 2/104). (4) nores harmful 0/100 (upper .037);
  EGC(M2) made 0 steps on nores (EGC(B0) 30, none harmful). (5) no-op bit-identity: all 0-step units exact.
- Real-task effect: EGC(M2) vs its memory M2_S log −.089 (−.183, −.018); certified refit is not better than the
  certified F+G. Steps by kind on real: PAIR 70, SHAPE 24, LIN 16, CONST 1.
- Not a win over boosting: EGC(M2) vs LGB log +.049 (.006, .100) — worse; vs EGC(B0) −.055 (−.118, +.014) — n.s.
Caveats (must accompany any claim):
- The null was re-defined after D3 (owner-approved, before this run, fresh seeds). Claim supported: "EGC's certified
  residual on top of an ARD memory is safe (no harmful consolidation on null / no-residual units) and helps where a
  residual exists"; NOT "EGC never consolidates under the null" (any-step rate is ~1–2%, above the .05 Wilson bound
  with 104 units), and NOT "EGC beats boosting".
- D4 FAILED: the ARD memory itself does not transfer to fresh tasks (qsar harmed). D5 not opened; D6 pruned.
Tables: D3b_TABLES.md; verdict.json; raw/.

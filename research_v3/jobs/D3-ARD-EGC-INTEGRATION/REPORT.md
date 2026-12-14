# D3-ARD-EGC-INTEGRATION — report (S1)
**Verdict: FAIL (locked gate (3): permuted-label false consolidation 2/104 = 1.9%, Wilson 95% upper .067 > .05).**
All other gate items pass. 248 units (real 24, perm 104, nores 100, pos 20), 0 failures, Kaggle CPU e15 × 2
(≈25 min each). Tables D3_TABLES.md, verdict.json, raw raw/d3_s1_{0,1}.jsonl.
| gate item | result |
|---|---|
| (1) real median RMSE(F+G)/RMSE(F) ≤ 1.01 | 1.000 ✔ |
| (2) gain ≥ 2% on ≥ 2/4 tasks or pos control | bike .90, diamonds .87 (moneyball, wind 1.00 — no step certified); pos n=2000 .75 ✔ |
| (3) perm false consolidation, Wilson upper ≤ .05 | **2/104, upper .067 ✘** (EGC(B0): 0/104) |
| (4) nores harmful consolidation | 0/100 (upper .037) ✔ — EGC(M2) certified no step in any nores unit; EGC(B0) certified steps in 32/100 without harm |
| (5) no-op equivalence, failures | all 0-step units bit-identical to F; 0 failures ✔ |
- Diagnostic of the two perm events (after the verdict): diamonds n=500 rep 9 (1 SHAPE step) and bike n=2000 rep 3
  (3 SHAPE steps); in BOTH the certified steps lowered test RMSE (4,067 vs 4,193; 184.5 vs 188.7) — G corrected an ARD
  memory that overfits permuted labels. This is what EGC certifies (joint risk below the memory reference), so the
  events are not violations of EGC's guarantee; they are violations of the stricter locked definition (any step under
  permuted labels = false). With 104 units, even 1 event fails the Wilson-upper rule (1/104 → .052): the gate demanded
  0 events from a level-.05 procedure. The verdict stands as locked.
- Value of G on top of ARD memory: EGC(M2) vs its S-only reference: mean log ratio −.067 (95% CI −.137, −.017).
  EGC(M2) vs EGC(B0): −.044 (−.116, .037, n.s.). EGC(M2) vs LightGBM: **+.087 (.018, .168) — worse than LGB**.
  Certified step kinds on real tasks: PAIR 90, SHAPE 48, LIN 22, CONST 16.
- Inside EGC the memory sees only S (60%) with familiarity gating; its reference RMSE is far above the full-train M2
  of D2 (diamonds n=500: 1,634 vs 811), which is why G finds room — and why EGC(M2) does not reach LGB.
- Runtime: median fit 15.7 s EGC(M2) vs 10.2 s EGC(B0) per unit.
- Consequence: D6-ARD-CONFIRM depends on D3 → pruned unless the owner approves a new dev job (D3b) with fresh seeds and
  a null defined before running as "certified step AND test risk worse than the reference" (the definition that
  matches EGC's guarantee, as already used for nores). D4 (memory-only M2 on fresh tasks) is independent and running.

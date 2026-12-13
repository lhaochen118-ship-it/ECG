# D10-S report — unit-level certification (screen)
Protocol locked bc59a41 (+ failure-capture amendment before any null result). Null run: Kaggle e10 v2 (CPU, 392 s);
power: local. Tables: `D10_TABLES.md`; verdict: `verdict.json`.

1. **Question.** Does the unit-level e-process (M1: unit split + unit e-process) control false consolidation when rows
   are clustered in units, where row-level procedures do not?
2. **Verdict: PASS** (screen level). For all claimed designs M1 false-consolidation = 0/2000 (Wilson upper ≤ 0.002);
   statistic-level δ = 0 rejection 0/2000 at every G.
3. **Caveat on N05_1to50.** 114/2000 units (5.7 %) were IMPLEMENTATION_FAILURE (`HuberLoss: delta must be positive`) → reported partially failed; the PASS rests on N01–N05_1to10 (7 cases,
   full) and does not rely on N05_1to50. **Corrected 2026-12-13:** the cause is a test-harness bug, not EGC: the unit split (G0-B `_fit`, split
   'group') put every unit in V when the dominant unit (72 % of rows) was drawn last (p = 1/20 ≈ the observed 5.7 %),
   so y_S was empty → median NaN → Huber δ = NaN (EGC already floors MAD = 0 by sd). Fixed in G0-B/sim.py (S never
   empty); failing reps now run, completed reps reproduce bit-identically; rerun as D10-C design C05. Not a
   type-I error; it needs a δ floor in EGC before any confirmation using extreme unit imbalance.
4. **Counterexample confirmed.** Row-level B0 under N02 (unit-level spurious signal): false rate 0.54; B2 cluster
   bootstrap 0.77; C1 row bootstrap 0.85. B1 (unit split, row e-process) breaks with ICC/imbalance: 0.053 (ICC 0.6),
   0.076 (1:10), 0.133 (1:50). At the statistic level the row e-process rejects 6.8–9.5 % and the row bootstrap ≈ 20 %
   at δ = 0.
5. **Power (the cost).** M1 is very conservative: δ = 0.2 needs G = 200 units (0.85); δ = 0.5 needs G ≥ 100 (1.00;
   0.27 at G = 50); δ = 0.1 is essentially undetectable up to G = 200 (0.10). Cluster bootstrap reaches 0.76–0.95 at
   δ = 0.2, G = 50–100 but has no anytime guarantee and fails N02.
6. **Not claimed.** N06 (between-unit dependence): M1 shows 0 false consolidations at ρ ≤ 0.9, but no theorem covers
   it; N07 (multiple checkpoints K) only for row/bootstrap methods.
7. **Implementation vs negative.** All reported rates are over completed units; failures are counted, not dropped
   silently. No proof/implementation mismatch observed.
8. **Generalisation limits.** Synthetic clustered data only; screening seeds; no real grouped datasets yet.
9. **Platform.** Null on Kaggle CPU (all methods same machine); power locally — comparisons within each phase are on
   one platform.
10. **No claims** of novelty/SOTA; unit-level e-processes are known (theorem.md cites the standard argument).
11. **Decision.** Advance D10-D: (a) harness split fix (done 2026-12-13, see point 3), (b) power
    improvement (e.g. variance-adaptive / predictable-mixture unit bets) with M1 as the floor, (c) real grouped tasks.
12. **Artifacts.** `raw/null_s0of1.jsonl` (30,000 rows), `raw/power_s0of1.jsonl` (32,000), `raw/pip_freeze.txt`,
    `analyse_d10.py`.

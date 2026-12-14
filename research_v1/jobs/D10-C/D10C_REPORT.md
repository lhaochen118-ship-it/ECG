# D10-C report — fresh confirmation of unit-level certification (Wave 3)
Protocol locked 00a08e8 before any run; local 4 vCPU (fork pool, 1 BLAS thread). 17,500/17,500 units, **0
implementation failures**. Tables: `D10C_TABLES.md`; verdict: `verdict.json`.

1. **Claim tested.** M1 (unit-disjoint split + unit-level e-process, EGC defaults, α = 0.05) controls false
   consolidation when units are independent, on designs and data structures never used before.
2. **Verdict: CONFIRMED.** In all 7 null designs M1 has 0/2000 false consolidations (Wilson upper 0.0019 ≤ 0.05, the
   stricter confirmation rule). C05 (the D10-S N05_1to50 case rerun after the harness split fix) has 0 failures and
   0/2000 false.
3. **Counterexamples reproduced on fresh designs.**
   - Exact duplicates within imbalanced units (C04): B0 row e-process 23.1 %, cluster bootstrap 35.6 % false.
   - R_mip (real instance structure, about 5 rows per unit): B0 6.2 %, cluster bootstrap 21.5 %.
   - Unit split + row e-process (B1) is invalid under imbalance and heterogeneity: Zipf 7.0 %, R_medicare 6.0 %, 1:50
     imbalance 14.2 %, random slopes 4.2 %.
   - B0 stays ≤ 0.4 % on the designs without duplication.
4. **Root-cause correction (D10-D alignment).** The D10-S failures were a test-harness split bug (empty S). With the
   fix, C05 runs 2000/2000 and completed D10-S reps reproduce bit-identically.
5. **Consolidation under the null on R_mip (12.4 %, none false).** Here y is independent of X, yet M1 consolidated in
   248 reps, and in every one the measured gain over the memory reference on fresh units was > 0. The gain is
   measured relative to the memory reference, which overfits unit noise on this tiny-unit structure. A candidate that
   is merely less wrong than the reference is a real improvement under the registered outcome, but it is not a
   discovery of X-signal. The fresh set is small (≈ 490 rows), so these gains are noisy. Reading: the guarantee is
   relative to the reference, as defined.
6. **Power / real targets (descriptive).** On real targets M1 consolidates 0 % (medicare, avocado) and 9.4 % (mip). The
   other methods consolidate more often (B1 up to 70 %, cluster bootstrap up to 40 %), with 2–18 % false. M1 is
   conservative, as in D10-S (power not re-gated).
7. **Fresh-unit pool sizes.** medicare ≥ 4,000 rows; avocado ≈ 1,020; mip ≈ 490. The smaller pools make the "true gain"
   for avocado and mip noisier. That affects only the classification of consolidated reps, and M1 had none false.
8. **Scope.** Independent units only. Between-unit dependence (D10-S N06) and temporal designs are not claimed.
   EGC regression path, d = 5 (real X reduced to 5 principal components), ≈ 600 rows per replication.
9. **Platform.** All methods of a replication ran on the same draw, in the same process, on one machine.
10. **No novelty claim.** Unit-level e-processes / cluster-level inference are known (theorem.md). The confirmed
    statement concerns this implementation inside EGC.
11. **Decision.** D10 is confirmed for its claimed class. Recommended next steps: make unit-level certification the
    default whenever a group column exists (a change to `ecl/` defaults would need the DECISIONS process and the
    equivalence test); then D10-D power work (variance-adaptive bets), since low power is the remaining cost.
12. **Artifacts.** `raw/full.jsonl` (17,500 rows), `raw/smoke.jsonl`, `sim_d10c.py`, `analyse_d10c.py`.

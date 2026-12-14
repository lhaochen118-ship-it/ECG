# D3-ARD-EGC-INTEGRATION — protocol (S1, locked before run)
Question: does EGC's certified residual learner G add value on top of the ARD memory (M2_800_50, chosen in D2)?
Code: research_v3/jobs/D-ARD/egc_ard.py (ARDMemory with KernelMemory's interface; EGCM = EGC with configurable
memory; EGCM(mem='B0') is bit-identical to ecl EGC — test_d3.py), sim_d3.py. EGC defaults unchanged (α=.05, γ=0,
val_frac .4, 3 folds, max 32 steps, additive family, familiarity gating on). Preprocessing (NumericPrep) on the
training rows; inside EGC: S/V split first; memory (incl. ARD length scales), fold memories, proposals and G are fit
on S (fold memories on fold-train parts of S); y_V only enters certification. Test: d03 ARD fits use only memory
context (unit test: changing y_V leaves memory predictions bit-identical).
Units: real = 4 screen tasks × n {500, 2000} × reps 0–2 (subsample seeds 74,000,000+); perm = same tasks with y
permuted before splitting × 13 reps (104 units); nores = synthetic d=8, smooth random-feature target (memory-friendly,
no sharp residual) × n × 50 reps; pos = same smooth part + sharp residual 1.5·1{x1>0, x2>0} + sign(x3) × n × 10 reps.
Arms per unit: EGC(B0) and EGC(M2), each reporting F (memory-only reference on S), G (lesion), F+G (final), refit
(not certified), steps certified, kinds, fit time; LGB on the full training rows (real, pos).
Gate (EGC(M2) vs its own memory-only reference M2_S):
 (1) real: median over units of RMSE(F+G)/RMSE(F) ≤ 1.01;
 (2) gain: mean ratio ≤ .98 on ≥ 2/4 real tasks, OR ≤ .98 in the positive control at both n;
 (3) perm: false consolidation (≥ 1 certified step) Wilson 95% upper ≤ .05 over the 104 units;
 (4) nores: harmful consolidation (≥ 1 step AND RMSE(F+G) > RMSE(F)) Wilson upper ≤ .05 over 100 units;
 (5) no-op equivalence: every 0-step unit has F+G bit-identical to F; 0 failures.
PASS: all. FAIL: (3)–(5) violated, or (1)–(2) fail (= G adds no value → stop EGC integration).
Reported, not gated: same numbers for EGC(B0); EGC(M2) vs LGB and vs EGC(B0); refit; runtime; steps by kind.
Platform: Kaggle CPU, 2 kernels, cap 2 h.

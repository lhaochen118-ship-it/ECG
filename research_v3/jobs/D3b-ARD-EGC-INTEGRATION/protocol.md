# D3b-ARD-EGC-INTEGRATION — protocol (S1 re-run, fresh seeds, locked before run)
Origin: D3 FAILED only on gate (3) (perm "any certified step" 2/104, Wilson upper .067); both events lowered test RMSE.
Owner approved (2026-12-14) re-defining the permutation null as *harmful* consolidation, on FRESH seeds; D3 data/results
are not reused for any gate.
Identical to D3 (code research_v3/jobs/D-ARD/sim_d3.py + egc_ard.py, same units, arms, EGC defaults, tasks, n grid,
leakage rules) except:
 - seed base 76,000,000 (`--base 76000000`; D3 used 74,000,000; D4 uses 75,000,000);
 - gate (3): perm harmful consolidation = (≥ 1 certified step AND RMSE(F+G) > RMSE(F)) — Wilson 95% upper ≤ .05 over
   the 104 perm units. The perm "any step" count is REPORTED, not gated.
Gates (1) median ratio ≤ 1.01; (2) gain on ≥ 2/4 real tasks or positive control at both n (≤ .98);
(4) nores harmful Wilson upper ≤ .05 over 100 units; (5) no-op bit-identity, 0 failures — unchanged.
PASS: all five. Otherwise FAIL → stop EGC integration (D6 pruned).
Reported, not gated: EGC(B0) numbers; EGC(M2) vs LGB and vs EGC(B0); refit; runtime; steps by kind; perm any-step.
Caveat stated in advance: D3 already showed EGC(M2) worse than LGB on real tasks (+.087 log); a D3b PASS supports
"certified residual on top of ARD memory is safe and sometimes helps", not "EGC beats boosting".
Platform: Kaggle CPU, 2 kernels, cap 2 h.

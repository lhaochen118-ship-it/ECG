# R0-REPRO — protocol (locked before run)

Hypothesis: the Wave-3 results (D10-C, D04-C) reproduce from the committed code on the audited commit
20a19881bab30b8be8dd1ee34b828eeaa3fcde0d (= remote HEAD at start, 13-12).

Cases:
1. D10-C `C05_N05_1to50` (2000 reps) and `C04_dup_imb` (2000 reps), all four arms, re-run locally (same platform as
   the original D10-C run: this container, 4 workers) with `research_v1/jobs/D10-C/sim_d10c.py:unit`.
2. D04-C synthetic H01–H04 (640 units = 4 gens x 2 n x 10 seeds x 8 arms) re-run on one Kaggle RTX PRO 6000 kernel
   (original platform; CPU-only torch, 1 thread/worker) with `sim_d04c.py synth`.
3. Cross-platform probe (descriptive): 8 local D04-C units (M1-ms, seed 0, every gen x n).

Primary metric: exact match of per-unit outputs (D10: consolidated/false/true_gain per arm; D04: risk, capture) and
of completed-unit counts; summary rates must match exactly. Tolerance: 0 for same-platform; cross-platform is
descriptive (max relative difference reported).
Verdict: PASS if (1) and (2) match exactly with 0 implementation failures; FAIL on any mismatch not explained by a
recorded nondeterminism; BLOCKED if a platform is unavailable.
Artifacts: raw/*.jsonl, compare.json, env.txt (git HEAD/status, pip freeze, sha256 of historical raw files),
verdict.json, REPORT.md.

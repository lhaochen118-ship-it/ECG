# VECTOR — hypotheses, reasoning, decisions, incidents (complete record, 2026-12-16 → 12-17)

Sources: this chat (archive `docs/chat_archive/SESSION_2026-12-16_VECTOR.md` plus the context summaries), the package
`reference_pkg/` (spec, agent prompt, prior art, mechanism probe), and every report under `results/`. Final numbers:
`STATUS_VECTOR.md`, `ALL_TESTS_VECTOR.md`.

## 1. Research question and hypotheses (from the package spec §0, made operational here)
- **H-V1 (main).** A single joint confidence event for the low-rank vector of directional gains of a *continuous* mixture
  family f + D a gives more power than discrete per-candidate/per-bin certificates at the same certified risk and labels.
  - *Result:* supported on known-law synthetic and semi-synthetic data (W2 G3/G4; R3-04).
  - *Not supported* on real development tasks (R3-03 NEG; see `results/w3_diag/DIAG.md`).
- **H-V2 (validity).** Under the declared structural model (‖θ‖ ≤ R, |e| ≤ ε, σ-sub-Gaussian noise) the certificate's
  harmful-deploy probability is ≤ α (+ δ in population mode).
  - *Result:* supported everywhere it was tested: W2 null CP upper ≤ .0076; E2E 0; real 0/100; semi null_shift .0068.
  - It fails where the theory says it must: S3 out-of-scope concept shift ~100% harmful, matching the T10 impossibility.
- **H-V3 (geometry).** The tightest simultaneous noise event depends on the feature geometry, and a label-free selector can
  pick it.
  - *Result:* the dev probe favoured coord (mean power .65 on M2 at n_V = 500 vs T3 ball .225, union .6, colopt 0).
  - T3* ≤ min(T3, HKZ) was verified for every k ≤ 64.
  - The selector arm (vec_sel) was weaker than coord on select-type shift: semi select .35 vs .78.
- **H-V4 (label efficiency vs SABER).** At equal power VECTOR needs fewer labels.
  - *Result:* G3 label reduction .80 / .50 / .875 / .95 on M1 / M2 / M3 / M4.
- **H-V5 (real utility, Gate B of the spec).** On ≥ 5/8 dev tasks the median gain is > 0, and it beats strong retraining on
  ≥ 2/8 tasks.
  - *Result:* **rejected** (0/8; 0/8).
  - On IID tasks the result is correct abstention: the V-estimated gain is ≤ 0 for every candidate.
  - On temporal tasks the population term (~.33–.54) is 35–900× the plug-in gain.
- **H-V6 (D-033 variant).** Clipping candidate directions together with range-scaled population terms or batch mode
  rescues real deployments.
  - *Result:* partial. Batch arms deploy 20/20 bike units with 0 harm, but at about ⅓ of the best gain.
  - Population variants: 0 deployments.

## 2. Key reasoning steps and design decisions (chronological)
1. **Reconciliation (C0-02).**
   - The package audited SHA 0b3b08f, where V6 had not run. HEAD had V6 SABER executed plus V7 SABER-X/CMM/X5/X6.
   - The note `reports/reconciliation.md` records this. The V7 CMM (clipped menu) is a *strong comparator* that the
     spec did not anticipate.
2. **Placement.** All code goes under `research_v7/vector/`, a sub-package, so the V7 locks (which glob
   `common/*.py` and `saberx/*.py`) stay valid. Own lock (`protocols/lock.py`) and own runner.
3. **Prior-art kill audit (W0, 8 full texts):**
   - Armstrong–Kolesár 2018; Hirshberg–Wager AML; Hirshberg–Maleki–Zubizarreta; Khan–Saveski–Ugander 2024;
     Almeida et al. COPA 2025 (weighted LTT); Zhang–Xie–Zhang 2026; Ghavamzadeh–Petrik–Chow SPI 2016; HKZ 2012.
   - Conclusion: the linear-weight bias + noise structure is *covered* (AK/HMZ). Not covered: the simultaneous noise
     ball over a continuum of a, deploy-if-positive with a regret bound, and the joint K-functional quadratic.
   - Verdict: no unresolved duplicate. **T12 (paper-level separation) is OPEN.**
4. **T3\* (new).** Chernoff over λ ∈ (0, ½): c² = σ² min_λ [log(1/α) + (k/2) log(1/(1−2λ))]/λ.
   - λ = ¼ gives T3, so T3\* ≤ T3 always.
   - Values (α .05, σ .5), T3 → T3\*: k = 1: 1.828 → 1.518; k = 2: 1.921 → 1.695; k = 4: 2.093 → 1.961;
     k = 8: 2.402 → 2.352; k = 32: 3.753 → 3.734.
   - HKZ (Thm 1) is dominated numerically for k = 1..64 at α ∈ {.05, .025, .01, .001}.
5. **Coord geometry is one-sided** (σ sqrt(2 log(K/α)) Σ a_k‖W_k‖), not the spec A.1's two-sided 2K/α.
   - Safety (T4) needs only lower deviations. Recorded in `reports/theorems.md`.
   - Consequence: T6 regret (which needs two-sided events) is claimed only for the ball geometries.
6. **ray2 geometry (new).** Rank one with signed v uses the two-sided constant σ sqrt(2 log(2/α)), valid whenever r == 1
   structurally. For r == 1, W is always rebuilt as the exact outer product, so no numerical rank underestimate is possible.
7. **Primary geometry chosen before any W2 result** by a dev probe (seed namespace "DEVPROBE", 40 reps per cell, rule
   fixed before the probe: highest mean power).
   - Probe power, M2 at n_V = 250 / 500:
     - coord .325 / .65
     - union .3 / .6
     - ball_opt (vec) .05 / .3
     - T3 0 / .225
     - colopt 0 / 0
   - H1 at n_V = 500: coord .95, union .9, ball .725.
   - All geometries = 1.0 on M1, M3, M4, R1, M4_samesign.
8. **Comparators made favourable on purpose.**
   - SABER uses J = 4 bins on the known support overlap, with kappa over the open bin.
   - Comparators certify population within-bin means without a target-batch adjustment (favourable to them).
   - direct_target (target labels) is information-asymmetric and never in a gate.
9. **Speed (owner rule: minimise wall time without changing results).**
   - Profiling at n_V = 2000 showed 4.1 of 6.3 s inside V6 betting `_log_e`.
   - Fix: `screened_lower` screens streams at θ = 0, then calls the unchanged V6 routine grouped by length.
     Decisions are bit-identical (A0-26b, maxdiff 0).
   - SABER penalties share one LCB pass.
   - W2 runs as one row per unit with per-replicate arrays (3108 units; estimated 10.6 h on 4 cores), split as LPT
     shards: 10 Kaggle CPU kernels + 4 local.
   - GPU was not used: the workload is many tiny conic programs.
10. **Equivalence to the package reference.**
    - Our `lcb` equals the reference `lcb` (maxdiff 0 over 200 random instances, ball_t3).
    - Our certify ≥ the reference SLSQP optimum in 100/100 cases (2.4 s total).
    - Reference tests pass 20/20 (REF check inside W1).
11. **W2 smoke "G1 FAIL"** (2/100 null events; LCB ~1e-6 at a ≈ .01) was judged a legitimate α-level event, not a code
    change. Screening and full: PASS.
12. **W3 design.**
    - The real family replicates the V7 X3 split/candidate rng stream exactly, so R3-08 can cross-check the CMM against
      the stored X3 rows (100/100 match).
    - Semi-synthetic: real california_housing covariates (rank-transformed 6 features) with the frozen W2 law.
13. **W3 screening → MILD_NEG → W3b.**
    - Four variants were registered in a protocol addendum and the job re-locked BEFORE the full read. The gate was
      unchanged.
    - W3 full: GATE_W3 FAIL. By D-033 this is utility FAIL for population mode; the code review is in HANDOFF and
      `results/w3_diag/DIAG.md`.

## 3. Incidents and fixes (all recorded; none changed a verdict)
| when | problem | fix |
|---|---|---|
| W1 smoke | A0-03 IndexError / overflow in `project_capped_simplex` for huge inputs | shift-invariant, overflow-safe projection (diff vs old 4e-15) |
| W1 | REF test failed with `python -I` | run the package tests with `-s -E`, cwd = package |
| W1 | `contrast.predict` clipped output, so the deployed predictor ≠ the certified one | return the unclipped f + Da; error if outside [0,1] ± 1e-12 |
| W0 | C0-06 looked for MECHANISM_PROBE.json in the wrong folder | look in `protocols/` and `reference_pkg/` |
| W0 | MANIFEST check failed after moving the JSONs | verify in the original zip tree: 0 failures |
| ops | lock invalidated by lock.py/run.py edits | relock with `allow_existing_raw`; W0 re-run PASS |
| Kaggle | shards 10–13 rejected ("Maximum batch CPU session count of 5") | ran locally as planned |
| Kaggle | slow pulls (src copied back) | `--file-pattern "^(out/.*|[^/]*\.log)$"`, BOOT deletes src |
| merge | 890 units missing (merged with N = 10) | merge with the full N = 14 (3108/3108) |
| repo size | W2 rows 79 MB | gzip (full 12 MB, screening 2.9 MB), plain rows gitignored |
| W3 full | cgroup OOM killed a pool worker, so `multiprocessing.Pool` hung with 9 units left | ProcessPoolExecutor + BrokenProcessPool, retry with half the workers |
| W3 full | root cause: cvxpy DPP Parameter (m × K) in the norm-1 term builds an O(m²) tensor (10.5 GB on diamonds) | ε blocks > 256 rows passed as constant data: 325 MB, 34 → 11 s; LCB diff ≤ 4.6e-12 (32 problems); diamonds unit decisions identical; all locks re-locked with `relock_note` |
| W5 smoke | vec5_clip_batch differed from the stored W3 value by 3e-7 on identical data: cvxpy 1.9.4 defaults to warm_start=True and re-uses the Clarabel solver via update(), so solutions depended on solve history | `warm_start=False`; W0–W3 re-locked; W3 full re-run: 0 decision changes, max abs diff of a 9.9e-5, of gain 2.4e-7 (`results/w3/RECHECK_FINAL_CODE.md`) |
| this archive | transcript read-back printed a Kaggle token into this chat's output (not into the repo) | read-backs now filter secrets; repo grep clean before commit |

## 4. Environment
- Local: Python 3.13, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, lightgbm 4.7.0, sklearn 1.10.0, cvxpy 1.9.4 + Clarabel.
  4 vCPU, ~15–16 GB RAM (cgroup).
- Kaggle CPU: numpy 2.1.3, scipy 1.16.3, cvxpy 1.6.7 (Clarabel). About 4× slower per core; queue and boot dominate.
  2 accounts (aliases e14/e15) × 5 CPU kernels.
- Versions are written per shard to `run_meta.jsonl`.
- Clarabel sometimes warns "Solution may be inaccurate". This is harmless: certify re-projects and recomputes the bound in numpy.

## 5. What a reviewer should check first
1. `reports/theorems.md`: T3\*, the one-sided coord/ray events, the population term T5, and T6 limited to two-sided geometries.
2. `baselines/comparators.py`, `INFO` dict: the information each comparator uses (fairness).
3. `results/w2/analysis.py` gates G1–G4 against `results/w2/protocol.md` (frozen before the full read).
4. `results/w3_diag/DIAG.md`: the quantitative reason for the real-data null.

## 6. W5 (next batch, 2026-12-17)
- H-V7 (EB population): variance-adaptive population terms make population mode usable at the benchmark's m.
  - *Result:* rejected. The lemma is valid and 6–10× tighter, but m_needed ≈ 10⁵ on bike.
- H-V8 (structural map): a piecewise-constant residual-shift map (F bins) captures more of the real gain.
  - *Result:* supported on bike: 2× the [1, d] map, 0 harm. Development only.
- H-V9 (union geometry helps on real data).
  - *Result:* rejected (≤ coord).

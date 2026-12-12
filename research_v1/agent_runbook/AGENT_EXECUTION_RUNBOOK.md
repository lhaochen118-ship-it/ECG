
# ECG — AGENT EXECUTION RUNBOOK V1.1
## Exact test cases, baselines, ablations, metrics, gates and job order

**Project:** ECG / EGC research  
**Repository:** https://github.com/lhaochen118-ship-it/ECG  
**Branch audited:** `claude/egc-stronger-memory`  
**Audited commit:** `9e3a996933f4d11f1589a1728bf876bcf7daed33`  
**Purpose:** tell the Coding Agent exactly what to implement and run.  
**Status:** execution specification; not a report of completed experiments.

---

# 0. Executive instruction to the Agent

Do not start by launching 12 broad parameter sweeps. First validate the code and protocol, then run a small smoke test for each independent direction, then execute the registered screening matrix. Every test below must answer a named scientific question.

The project has **12 independent research directions**. Each direction has:
- an explicit hypothesis;
- named synthetic and/or real-data cases;
- a baseline/control set;
- a small, predeclared ablation set;
- primary and diagnostic metrics;
- a pass/fail/inconclusive gate;
- its own development and confirmation jobs.

**No Dxx direction is a dependency of Dyy.** A failure in D04 must not stop D05 or D10. Once Dxx-S passes, start Dxx-D immediately; do not wait for the other screening jobs.

## 0.1 Non-negotiable execution rules

1. Preserve the historical repository and results. Work in a new worktree/branch or isolated research directory.
2. Do not restart the old stopped orchestration loop unless the project owner explicitly authorizes it.
3. Verify the audited commit. If the repository has moved, record the new commit and diff; do not silently substitute code.
4. Never use a historical holdout as a fresh confirmation set.
5. Never tune on the final test set. Use nested validation or OOF predictions for all model selection and routing.
6. Use 3 seeds for screening; use 5–10 seeds for confirmation where randomness is material.
7. Use dataset/group as the inferential unit. Seeds and folds are repeated measurements nested inside a dataset, not independent datasets.
8. Maximum 3 predeclared levels for one primary hyperparameter during screening. Do not create dense grids.
9. Run one smoke test (one dataset, one seed, reduced budget) before full screening for each new implementation.
10. Keep every negative and inconclusive result with logs, hashes and exact configs.
11. Distinguish implementation failure from a scientifically negative result.
12. Separate certified predictor, refit predictor and unmodified base predictor in all result tables.
13. Do not claim Huber-risk guarantees for RMSE, or IID guarantees for grouped/temporal observations.
14. Respect model/data licenses. TabPFN-3.5 and LimiX-2 must be used only in the ways permitted by their exact current licenses. Do not distill or train on restricted outputs.
15. Do not declare SOTA, novelty or paper readiness from screening results.

## 0.2 Status vocabulary

- `PASS`: all registered gate criteria met.
- `FAIL`: valid, adequately powered test contradicts the registered hypothesis or misses the practical gate.
- `INCONCLUSIVE`: uncertainty is too large or the dataset panel is insufficient.
- `IMPLEMENTATION_FAILURE`: code/protocol did not test the hypothesis.
- `EXPLORATORY`: post-hoc result not eligible as confirmatory evidence.

---

# 1. Execution order and dependency graph

## Wave 0 — common gates

Run the four Wave-0 jobs in parallel where technically possible. They are common gates for confirmatory claims, not scientific directions.

| Job | Exact task | Must pass before |
|---|---|---|
| G0-A | Code integrity, equivalence, reproducibility and provenance | All Wave-1 screens |
| G0-B | Statistical protocol, grouping, duplicate and temporal split validation | All confirmatory claims |
| G0-C | Baseline environment and smoke benchmarks | Wave-1 comparisons |
| G0-D | Fresh dataset panel, metadata and split manifests | Wave-1 screens |

G0-C may begin baseline installation/smoke tests while G0-A/B are running. Do not freeze benchmark conclusions until G0-A/B have passed.

## Wave 1 — independent screens

After G0-A, G0-B, G0-C and G0-D pass, launch:

`D01-S, D02-S, D03-S, D04-S, D05-S, D06-S, D07-S, D08-S, D09-S, D10-S, D11-S, D12-S`

These are independent. Share cached baseline predictions only when the exact model, checkpoint, dataset, preprocessing and split hashes match.

## Wave 2 — immediate direction-specific development

When `Dxx-S` passes, launch `Dxx-D` immediately. Do not wait for other Dyy screens.

If `Dxx-S` fails, mark only Dxx descendants as stopped. Preserve the negative result and continue other directions.

## Wave 3 — fresh confirmation

Select only the strongest 2–4 directions using the registered scientific criteria. Run `Dxx-C` on fresh datasets/domains that were not used for screening or method selection.

## Dependency graph

```text
G0-A ─┐
G0-B ─┼──> G0 PASS ──> D01-S ──> D01-D ──> D01-C (if selected)
G0-C ─┤             ├> D02-S ──> D02-D ──> D02-C (if selected)
G0-D ─┘             ├> D03-S ──> D03-D ──> D03-C (if selected)
                    ├> ...
                    └> D12-S ──> D12-D ──> D12-C (if selected)

There are NO cross-direction edges. D04 does not gate D05.
D01 does not gate D02. D10 does not gate any predictive direction.
```

---

# 2. Wave 0 — exact tests

## G0-A — code integrity and reproducibility

Run these checks in order:

| Test ID | Test case | Procedure | Pass criterion |
|---|---|---|---|
| G0-A-01 | Clean environment | Create a fresh environment from a pinned lockfile; record Python, OS, CPU/GPU, CUDA, BLAS and package versions | Environment can be recreated; lockfile hash stored |
| G0-A-02 | Full unit suite | Run all repository tests, not a hand-picked subset | All tests pass or every failure is classified |
| G0-A-03 | Reference equivalence | Compare optimized EGC operations against `ecl/_reference/` on fixed synthetic inputs | Outputs agree within a predeclared numerical tolerance |
| G0-A-04 | Determinism | Repeat the same fixed-seed job twice | Same split/config; outputs equal within deterministic tolerance |
| G0-A-05 | Numerical edge cases | Test constant columns, duplicate rows, all-missing columns, one-class labels, n<d, d>n, near-singular kernels and extreme scales | No silent NaNs, invalid probabilities or unhandled crashes |
| G0-A-06 | Real TFM integration | Compare the actual `TFMMemory` batched prediction path with stock model inference | Prediction equivalence within tolerance; not a fake/mock-only test |
| G0-A-07 | Provenance | Attach commit, code hash, config hash, data hash, split hash, checkpoint hash and environment hash to each result | No result without complete provenance |

**Required outputs:** `G0-A/test_report.md`, `environment.lock`, `provenance_schema.json`, raw test logs, failure list.

## G0-B — statistical validity

Run at least 2,000 Monte Carlo replications for each null design below. Use a nominal one-sided false-consolidation level of 0.05 unless the theorem/algorithm specifies another registered alpha.

| Test ID | Null data-generating case | Deliberate failure being tested |
|---|---|---|
| G0-B-01 | IID rows, independent train/proposal and validation samples | Baseline calibration |
| G0-B-02 | Exact duplicate rows randomly split at row level | Leakage across S/V |
| G0-B-03 | Near-duplicate rows with shared latent source | Dependence hidden by non-identical values |
| G0-B-04 | Cluster random-intercept data: y_ig = μ + b_g + ε_ig | Within-group correlation |
| G0-B-05 | Repeated entities across time | Same entity appears in multiple periods |
| G0-B-06 | Autocorrelated temporal sequence, e.g. AR(1) residuals | Time dependence |
| G0-B-07 | Adaptive search over 1, 10, 50 and 100 candidate blocks | Multiple testing/adaptive selection |
| G0-B-08 | Null plus group imbalance / rare class | Split-induced class and group imbalance |

Compare:
- row split + current row-level evidence process;
- group split + group-level evidence process;
- row bootstrap;
- group/cluster bootstrap;
- temporal block evaluation (descriptive unless a valid sequential theorem is proved).

**Pass criterion:** the method may claim validity only for designs covered by its assumptions. For each claimed design, false-positive rate must be statistically compatible with the registered alpha; report a Wilson/Monte Carlo interval. Do not use a point estimate alone. For temporal dependence, do not claim the IID or independent-cluster guarantee without a separate proof.

**Power cases:** after null calibration, run alternatives with standardized effects 0.1, 0.2 and 0.5, and report power/stopping time. Do not optimize the method on the same random seeds used for the final calibration report.

**Required outputs:** `G0-B/null_calibration.csv`, `power.csv`, `protocol.md`, proof/assumption note, simulation code and seeds.

## G0-C — baseline refresh

First run a 6-task smoke panel; then expand to the full panel after the environment works.

Required model families:
- current EGC / KernelMemory;
- TabICLv2 pinned checkpoint;
- CatBoost;
- LightGBM;
- XGBoost;
- RealMLP or another strong neural tabular baseline;
- TabPFN-3.5 if its current license and compute requirements permit evaluation;
- Kumo Tabular if its current release and hardware are available;
- LimiX-2 only for license-permitted evaluation.

Do not silently drop a model. If unavailable, write the exact reason, license restriction, hardware issue or install failure.

| Test ID | Case | Procedure |
|---|---|---|
| G0-C-01 | IID small/medium | 3 classification + 3 regression tasks, train-only preprocessing |
| G0-C-02 | Mixed-type | At least 2 tasks with numeric, categorical and missing values |
| G0-C-03 | Grouped | At least 2 tasks with entity/group holdout |
| G0-C-04 | Temporal | At least 2 forward-chaining tasks |
| G0-C-05 | High-dimensional | At least 2 tasks with d≥100 or d>n |
| G0-C-06 | Runtime/memory | Measure fit time, inference time, peak RAM and peak VRAM |

**Required outputs:** pinned model manifest, model availability/license table, baseline predictions, metrics and resource report.

## G0-D — fresh dataset panel

Build a manifest of at least 24 eligible tasks, preferably 4 tasks in each regime below. Do not force an invalid dataset into a regime just to fill a quota.

| Regime | Minimum | Required metadata |
|---|---:|---|
| IID mixed-type | 4 | target, numeric/categorical columns, missingness |
| Grouped/entity | 4 | group ID, number of groups, rows/group |
| Temporal | 4 | timestamp/order, forward split definition |
| High-dimensional | 4 | n, d, sparsity and feature types |
| High-cardinality/rare class | 4 | cardinalities, class frequencies |
| Large-scale / missingness-heavy | 4 | n, missing rate, memory footprint |

Rules:
- Use only datasets with clear provenance and permitted research use.
- Prefer established benchmark repositories (e.g. TabArena/OpenML/BeyondArena) where the exact task and split are documented.
- Store raw data hash and source/version.
- Never infer group/time columns from row order without evidence.
- Keep the historical holdout sealed.
- Each dataset must have a task card: why it is included, target metric, split rule, leakage risks and license.

**Required outputs:** `dataset_manifest.csv`, `dataset_cards/`, raw hashes, split hashes and a fresh-screen/confirmation partition.

---

# 3. Shared evaluation protocol for all directions

## 3.1 Data split rules

| Data type | Required split |
|---|---|
| IID | Repeated stratified/random split with train-only preprocessing |
| Grouped | GroupKFold or leave-groups-out; a group cannot appear in both train and test |
| Temporal | Forward-chaining / rolling-origin; never random shuffle |
| Duplicate-heavy | Deduplicate or group exact/near duplicates before splitting; report both deduplicated and original estimands if useful |
| High-cardinality | Preserve raw category IDs; do not ordinal-encode and then treat as continuous unless the method explicitly models that encoding |
| Missingness-heavy | Fit imputation/normalization on train only; include missingness indicators where method supports them |

## 3.2 Metrics

- Regression primary metric: RMSE or MAE, chosen per task before the run. If a method certifies Huber loss, report Huber risk separately.
- Classification primary metric: log-loss; also report AUROC/AUPRC and balanced accuracy when class imbalance makes them relevant.
- OOD/grouped: worst-group or worst-environment risk is mandatory.
- Calibration: Brier score and ECE, with calibration protocol fixed in advance.
- Efficiency: fit time, inference time per 1,000 queries, peak RAM, peak VRAM, trainable parameters and context size.
- Discovery tasks: exact mechanism recovery, subspace error, equation complexity or recovery stability, as applicable.

## 3.3 Statistical reporting

For each dataset, first aggregate seeds/folds into a dataset-level estimate. Then compare methods across datasets using paired dataset-level effects. Report:
- per-dataset effect;
- median and mean paired effect;
- 95% interval;
- win/tie/loss counts;
- practical-equivalence region;
- corrected p-value if used;
- all negative/inconclusive tasks.

Use a paired permutation/sign-flip or a justified hierarchical model. Apply Holm correction to the registered family of primary comparisons. Never count 3 seeds × 10 folds × 12 datasets as 360 independent datasets.

## 3.4 Required controls

Every new method must be compared with:
1. the current repository baseline relevant to the direction;
2. the strongest relevant non-neural/tree baseline;
3. the strongest permitted TFM baseline where the direction involves tabular prediction;
4. a simple control that isolates the proposed mechanism;
5. a matched-compute or matched-context control where efficiency is claimed.

---

# 4. D01 — Model-native TFM adaptation

**Question:** Can a small task-specific update improve a frozen TFM beyond the published DiagScale baseline without overfitting the small context?

## D01 test cases

| Case ID | Exact condition | What it isolates |
|---|---|---|
| D01-T01 | IID, n_train ∈ {128, 512, 2,048}; balanced classification/regression | Low-data adaptation |
| D01-T02 | Mixed-type + missing values | Adaptation under heterogeneous inputs |
| D01-T03 | Group-held-out evaluation | Whether adaptation memorizes entities |
| D01-T04 | Forward temporal evaluation | Whether adaptation survives temporal shift |
| D01-T05 | Frozen-backbone control with shuffled labels during adapter fitting | Detects accidental leakage / spurious optimization |

## D01 methods to run

- B0: frozen TFM, no adaptation.
- B1: published DiagScale implementation/configuration, used as prior-art baseline.
- M1: low-rank Q/K adapter, zero-initialized so initial predictions match frozen TFM.
- M2: hierarchical-shrinkage adapter across layers/heads.
- C1: parameter-count-matched random/fixed adapter control.

Do not call a reimplementation of DiagScale a novel method.

## D01 ablations

- Q-only vs K-only vs Q+K (one controlled ablation).
- Global adapter vs per-layer adapter.
- Rank ∈ {1, 4, 8}; do not add more ranks during screening.
- Adapter regularization on/off.

## D01 metrics and gate

Primary: task loss (RMSE/MAE or log-loss). Secondary: calibration, trainable parameter count, adaptation time, inference overhead.

**PASS:** the proposed extension beats DiagScale on the predeclared target regime with a dataset-level interval excluding zero; OR is within 1% of DiagScale while reducing adaptation cost by at least 2×.

**FAIL:** no stable gain over DiagScale, or calibration/latency harms erase the benefit.

**Output:** `D01-S/results.parquet`, per-task predictions, adapter configs/checkpoints, ablation report and a short mechanism analysis.

---

# 5. D02 — Query-conditioned context retrieval

**Question:** Can a context selector improve the examples supplied to a TFM without distorting label/group composition?

## D02 test cases

| Case ID | Exact condition | What it isolates |
|---|---|---|
| D02-T01 | Balanced IID, 2 context sizes | Basic retrieval value |
| D02-T02 | Rare class prevalence 1%, 5%, 20% | Rare-class collapse |
| D02-T03 | Group imbalance: largest group ≥10× smallest | Group coverage |
| D02-T04 | Exact and near duplicates concentrated in one region | Duplicate domination |
| D02-T05 | Group-held-out and temporal query sets | Retrieval under shift |
| D02-T06 | Context budgets 128, 512, 2,048 (or model limit) | Context-size/compute trade-off |

## D02 methods to run

- B0: full available context.
- B1: matched-size random context, repeated with fixed seeds.
- B2: nearest-neighbor retrieval.
- B3: attention-guided retrieval from the strongest relevant prior art.
- M1: relevance + diversity constrained retrieval.
- M2: relevance + diversity + label/group coverage constrained retrieval.

## D02 ablations

- Remove diversity penalty.
- Remove label/group coverage constraint.
- Replace relevance score with random score while keeping set-size/diversity fixed.
- Compare query-independent and query-conditioned selection.

## D02 metrics and gate

Primary: task loss. Diagnostics: selected-context class proportions, group proportions, duplicate rate, average pairwise similarity, query coverage, retrieval latency.

**PASS:** M1/M2 beats attention retrieval and matched random on the predeclared regime, with no severe rare-class or worst-group collapse.

**FAIL:** gain disappears against matched random, or selected contexts systematically remove rare classes/groups.

**Output:** selected row IDs, context statistics, predictions, metrics and ablations.

---

# 6. D03 — Typed multi-scale memory geometry

**Question:** Is the current isotropic RBF memory failing because it imposes the wrong geometry on mixed tabular data?

## D03 test cases

| Case ID | Exact synthetic/real condition | What it isolates |
|---|---|---|
| D03-T01 | Numeric features with anisotropic scales and only 2 relevant dimensions | ARD/local geometry |
| D03-T02 | Numeric + nominal categorical + ordinal categorical | Mixed-type distance |
| D03-T03 | Missingness correlated with target and missingness independent of target | Missingness semantics |
| D03-T04 | High-cardinality category with rare levels | Category sparsity |
| D03-T05 | Irrelevant/noisy dimensions d ∈ {50, 200} | Metric robustness |
| D03-T06 | Real mixed-type tasks at n≈500 and n≈5,000 | Practical scalability |

## D03 methods to run

- B0: current isotropic RBF KernelMemory.
- B1: typed Gower/mixed-distance kernel.
- M1: ARD numeric + categorical + missingness multi-kernel.
- M2: one local/adaptive-scale variant, only if M1 shows a meaningful signal.

Do not run every possible kernel family. M2 is conditional on M1 or a clear diagnostic showing local-scale failure.

## D03 ablations

- Numeric-only vs numeric+categorical vs numeric+categorical+missingness.
- Fixed global bandwidth vs train-only adaptive bandwidth.
- Exact kernel vs Nyström approximation on one large task.

## D03 metrics and gate

Primary: fraction of the current memory-to-best-baseline error gap closed. Secondary: RMSE/log-loss, fit/predict time, peak RAM, approximation error.

**PASS:** close at least 25% of the current memory-to-best-model gap on the predeclared target regime, while staying within 3× current-memory runtime and a registered memory budget.

**FAIL:** gain requires dense tuning, does not beat current RBF robustly, or runtime/memory erases the improvement.

**Output:** kernel matrices/diagnostics, bandwidths, predictions, resource profile and ablation table.

---

# 7. D04 — Latent low-dimensional mechanism discovery

**Question:** Can a learner recover low-dimensional mechanisms that the axis-aligned CONST/LIN/SHAPE/PAIR candidate library misses?

## D04 synthetic generators

Use fixed generator code and publish the true latent basis B, coefficients and random seeds.

| Generator ID | Definition | Intended failure mode |
|---|---|---|
| D04-G01 Rotated ridge | x∈R^100; u=Bᵀx with rank r=2; y=sin(2u₁)+0.5u₂²+ε | Relevant directions are rotated away from coordinate axes |
| D04-G02 Pure XOR | x₁,x₂∈{-1,+1}; y=sign(x₁x₂) with label noise | No univariate main effect |
| D04-G03 Multiplicative | y=x₁x₂+0.5x₃x₄+ε | Pure pair interactions |
| D04-G04 Sparse 3-way | y=x₁x₂x₃+ε with remaining dimensions nuisance | Higher-order interaction |
| D04-G05 Nuisance/high-dimensional | d=200; only 3 latent directions predictive; remaining features noise/correlated nuisance | Sample efficiency and feature selection |

Use sample sizes n ∈ {256, 1,024, 4,096}; 3 seeds for screening. Add d=500 only as one stress test after the d=200 implementation is stable.

## D04 real-data cases

Select 4 high-dimensional real tasks with documented feature types and split provenance. Include at least:
- one d>n task;
- one sparse high-dimensional task;
- one mixed/nonlinear task;
- one domain-held-out task if available.

## D04 methods to run

- B0: current additive EGC candidate library.
- B1: CatBoost or LightGBM.
- B2: MLP.
- B3: RFM/AGOP or the strongest available feature-learning baseline.
- M1: proposed sparse multi-index / projection-pursuit learner.

## D04 ablations

- learned projection vs random projection;
- rank r=1 vs r=2 vs r=4;
- sparse vs dense projection;
- nonlinear head vs linear head on the learned subspace.

## D04 metrics and gate

Primary: held-out predictive risk. Synthetic diagnostic: principal-angle/subspace recovery error between estimated and true B. Also report sample-efficiency curves and stability across seeds.

**PASS:** M1 shows a reproducible advantage over the strongest relevant baseline in at least one predeclared high-dimensional regime AND recovers the latent subspace substantially better than random/chance controls across multiple seeds.

**FAIL:** predictive gains disappear against RFM/AGOP or the method cannot recover the known latent structure.

**Output:** generator definitions, true/estimated B, subspace errors, predictions, learning curves and ablations.

---

# 8. D05 — Cross-environment invariant mechanism learning

**Question:** Can a predictor retain stable predictive mechanisms when shortcuts change across environments?

## D05 test cases

| Case ID | Exact condition | What it isolates |
|---|---|---|
| D05-T01 | Synthetic stable causal signal + spurious feature correlated with target in train environments | Invariance benefit |
| D05-T02 | Spurious correlation reverses sign in held-out environment | Shortcut failure |
| D05-T03 | No invariant predictor exists / mechanism changes across environments | Counterexample and failure boundary |
| D05-T04 | Group-held-out real dataset with ≥3 environments | Real-world worst-group generalization |
| D05-T05 | Temporal domain shift with documented time blocks | Environment vs time distinction |

For D05-T01/T02, define the stable target mechanism explicitly (e.g. y=f(x_causal)+ε) and change only the environment-specific correlation between x_spurious and y. For D05-T03, deliberately change f across environments to test whether the method incorrectly assumes invariance.

## D05 methods to run

- B0: ERM.
- B1: tuned CatBoost/LightGBM.
- B2: Group-DRO.
- B3: IRM or another established invariant baseline, only where assumptions/data support it.
- M1: proposed invariant mechanism learner.

## D05 ablations

- Remove environment labels.
- Remove invariance penalty.
- Train on one vs multiple environments.
- Evaluate average-risk and worst-environment risk separately.

## D05 metrics and gate

Primary: worst-environment loss. Secondary: average loss, variance across environments, calibration and subgroup error.

**PASS:** at least 5% improvement in worst-environment risk on multiple independent datasets, without more than 2% relative degradation in average risk (unless a different application-specific margin was registered before the run).

**FAIL:** improvement appears on one dataset only, depends on leaked environment/target information, or average risk collapses.

**Output:** environment split manifest, per-environment predictions/metrics, worst-group plots and ablations.

---

# 9. D06 — Shift-aware online adaptation and risk control

**Question:** Can the learner detect the kind of shift and adapt without reacting to noise or transient changes?

## D06 stream generators

Use 10 chronological blocks per stream; predeclare the change point. Each stream must preserve temporal order.

| Generator ID | Shift | Exact construction |
|---|---|---|
| D06-G01 | No-shift control | Same P(X,Y) in all 10 blocks |
| D06-G02 | Covariate shift, abrupt | P(X) changes at block 6; P(Y|X) unchanged |
| D06-G03 | Covariate shift, gradual | P(X) drifts across blocks 4–7; P(Y|X) unchanged |
| D06-G04 | Label shift | P(Y) changes at block 6; class-conditional P(X|Y) stable |
| D06-G05 | Concept drift, abrupt | P(Y|X) changes at block 6 |
| D06-G06 | Concept drift, gradual | P(Y|X) changes progressively across blocks 4–7 |

## D06 methods to run

- B0: frozen/static model.
- B1: periodic full retraining.
- B2: online update without shift detection.
- B3: shift detector + update.
- M1: proposed shift-type-aware adaptation + recalibration.
- C1: oracle change-point/type indicator, diagnostic upper bound only (not a deployable baseline).

## D06 ablations

- detector off;
- density-ratio weighting off;
- recalibration off;
- abrupt-only vs gradual-aware detector.

## D06 metrics and gate

Primary: cumulative prequential loss. Secondary: detection delay, false alarms on no-shift stream, effective sample size of weights, calibration/coverage and rollback/update count.

**PASS:** ≥5% reduction in cumulative loss in at least one predeclared shift family, with false alarms and calibration within registered bounds.

**FAIL:** adaptation is worse than static/periodic retraining, or false alarms are excessive on D06-G01.

**Output:** time-indexed predictions, drift alarms, weights, adaptation log and cumulative-risk curves.

---

# 10. D07 — Uncertainty/disagreement-driven specialist router

**Question:** Can an OOF-trained router select among complementary tabular experts on unseen tasks without overfitting validation?

## D07 test cases

| Case ID | Exact condition | What it isolates |
|---|---|---|
| D07-T01 | IID small/medium mixed tasks | Standard routing |
| D07-T02 | High-dimensional tasks | Tree vs neural/TFM specialization |
| D07-T03 | Group-held-out tasks | OOD routing |
| D07-T04 | Temporal tasks | Time-shift routing |
| D07-T05 | Expert failure injection: one expert deliberately degraded | Whether router detects expert unreliability |
| D07-T06 | Dataset/domain held out from router training | Meta-generalization |

## D07 experts and methods

Experts: TabICLv2, permitted TabPFN-3.5/Kumo, CatBoost/LightGBM, RealMLP and one local/structural model. Record unavailable experts; do not silently change the panel.

Compare:
- B0: best single expert selected on training-side validation (deployable selector).
- B1: uniform averaging.
- B2: OOF stacking.
- M1: dataset-level router.
- M2: query-level router using calibrated uncertainty/disagreement.
- C1: oracle best expert on test data, upper bound only; never report as a deployable method.

## D07 ablations

- router without uncertainty features;
- router without dataset metadata;
- router trained on in-sample instead of OOF predictions as a leakage demonstration only;
- fallback-to-best-fixed-expert enabled/disabled.

## D07 metrics and gate

Primary: paired task loss against the best fixed expert. Secondary: worst-group loss, router regret, calibration, expert selection frequency and inference cost.

**PASS:** the router beats the best fixed expert on fresh held-out datasets/domains and does not cause a practically important worst-group degradation.

**FAIL:** gain disappears under nested/leave-domain-out validation or depends on in-sample leakage.

**Output:** OOF prediction store, router features/weights, per-task routing decisions and test results.

---

# 11. D08 — Symbolic/programmatic mechanism discovery

**Question:** Can constrained program search recover the true mechanism, not merely fit the observed samples?

## D08 synthetic equation families

| Generator ID | Equation family | Main test |
|---|---|---|
| D08-G01 | Linear + sparse polynomial | Basic recovery |
| D08-G02 | Multiplicative / interaction | Pure interaction |
| D08-G03 | Trigonometric/compositional | Nonlinear composition |
| D08-G04 | Rational / ratio function | Singularities and domain constraints |
| D08-G05 | Sparse higher-order expression | Complexity control |
| D08-G06 | Dimensionally constrained physical-style equation | Use of units/constraints |

For each family, use noise levels 0%, 5%, 20% and sample sizes 128, 512, 2,048. Use 3 seeds for screening. Do not create a full Cartesian product with many extra search hyperparameters.

## D08 real-data cases

Select 4 scientific/engineering datasets with meaningful variables and, where possible, units or domain constraints. Document why equation discovery is scientifically meaningful.

## D08 methods to run

- B0: PySR or strongest available symbolic regression baseline.
- B1: sparse regression / SINDy where applicable.
- B2: AI Feynman or another established constrained method where applicable.
- M1: proposed constrained program/equation search.
- B3: CatBoost/MLP for predictive-risk reference only.

## D08 ablations

- complexity penalty off;
- dimensional/domain constraints off;
- search budget matched across methods;
- repeated seeds to assess equation stability.

## D08 metrics and gate

Primary: exact/structural equation recovery on synthetic data. Secondary: test risk, expression complexity, dimensional validity, extrapolation and recovery stability.

**PASS:** better equation recovery or stability than strong symbolic baselines; prediction-only improvement is insufficient for a symbolic-discovery claim.

**FAIL:** expressions are unstable, unnecessarily complex or fail to recover known generators.

**Output:** expression trees, canonicalized equations, recovery scores, complexity and stability report.

---

# 12. D09 — Predictive memory/context compression

**Question:** Can a smaller support context retain nearly all of a full-context model's predictive performance?

## D09 test cases

Use 8 large-context tasks:
- 2 balanced IID;
- 2 rare-class/high-cardinality;
- 2 grouped/entity;
- 2 temporal or shifted.

For every task, test context budgets 10%, 25%, 50% of the available context (and full context as reference).

## D09 methods to run

- B0: full context.
- B1: random subset, repeated with fixed seeds.
- B2: k-center selection.
- B3: leverage/coreset selection.
- M1: diversity + label/group coverage support-set selection.

## D09 ablations

- remove label/group coverage;
- remove diversity;
- use random selection with identical budget;
- report selection time separately from inference time.

## D09 metrics and gate

Primary: relative degradation from full-context primary loss. Secondary: rare-class recall, worst-group loss, calibration, context size, selection latency and inference latency.

**PASS:** at 25–30% context cost, relative degradation is ≤1% on multiple datasets, without severe rare-group loss.

**FAIL:** average performance looks good but rare classes/groups are dropped, or selection overhead erases inference savings.

**Output:** selected row IDs, context budgets, per-group coverage, metrics and latency breakdown.

---

# 13. D10 — Cluster-aware anytime-valid certification

**Question:** Can the evidence process control false consolidation when independent units are groups rather than rows?

## D10 null cases

Run ≥2,000 replications per null case and per method.

| Case ID | Data-generating process | Correct independent unit |
|---|---|---|
| D10-N01 | IID rows | Row |
| D10-N02 | Exact duplicate rows within groups | Group/source |
| D10-N03 | Random-intercept clusters with ICC ∈ {0.1, 0.3, 0.6} | Group |
| D10-N04 | Repeated entity measured multiple times | Entity |
| D10-N05 | Group-size imbalance (1:10 and 1:50) | Group |
| D10-N06 | AR(1) temporal residuals with ρ ∈ {0.3, 0.6, 0.9} | Time block/process; requires separate assumptions |
| D10-N07 | Adaptive candidate search over 1, 10, 50, 100 candidates | Same independent unit as sampling design |

## D10 alternative/power cases

Use standardized effects 0.1, 0.2 and 0.5; group counts 20, 50, 100 and 200. Report power and stopping time. If a group count makes the test impossible or underpowered, report that limitation rather than silently changing the alpha.

## D10 methods to compare

- B0: current row-level split + current e-process.
- B1: group split + current row-level process (diagnostic; not automatically valid).
- M1: group-level bounded statistic + group-level e-process with a proved theorem.
- B2: cluster bootstrap / group-level paired inference.
- B3: temporal block method only if its dependence assumptions are explicitly proved.
- C1: invalid row bootstrap under clustering as a negative control.

## D10 required mathematical deliverables

- Define filtration and independent unit.
- Define bounded statistic and show its lower bound.
- Prove the conditional expectation/null condition.
- Show how candidate multiplicity is controlled.
- State exactly what is not covered (e.g. arbitrary temporal dependence).
- Include a counterexample where row-level validity fails under group dependence.

## D10 metrics and gate

Primary: false-consolidation/type-I error with Monte Carlo interval. Secondary: power, average stopping time and effect-size sensitivity.

**PASS:** type-I error is controlled for every design for which the theorem claims validity, and power is separately characterized.

**FAIL:** any claimed regime materially exceeds the registered false-positive tolerance, or the proof does not match the implementation.

**Output:** theorem/proof note, simulation code, null/power tables, MC intervals and failure cases.

---

# 14. D11 — Reversible continual learning

**Question:** Can reversible memory/model updates reduce forgetting and cumulative stream risk when the data-generating process changes?

## D11 stream cases

| Case ID | Stream | Test |
|---|---|---|
| D11-T01 | Class-incremental, classes arrive in phases | Catastrophic forgetting |
| D11-T02 | Covariate drift, stable P(Y|X) | Update usefulness under covariate shift |
| D11-T03 | Concept drift, P(Y|X) changes | Need to replace stale knowledge |
| D11-T04 | Abrupt and gradual change | Detection/update delay |
| D11-T05 | No-drift control | False updates and unnecessary rollback |

Use 10 phases per stream; keep phase boundaries fixed across methods. Use 3 seeds for screening.

## D11 methods to run

- B0: static model.
- B1: periodic full retraining.
- B2: online update.
- B3: replay-based continual learning.
- M1: reversible versioned memory update with evidence-triggered rollback.

## D11 ablations

- rollback disabled;
- drift detector disabled;
- replay disabled;
- update threshold fixed vs evidence-based.

## D11 metrics and gate

Primary: cumulative prequential loss. Secondary: forgetting/backward transfer, detection delay, false rollback, number of updates, memory growth and recovery after rollback.

**PASS:** reduce cumulative loss/forgetting in at least two distinct stream regimes while keeping false rollback within the registered limit.

**FAIL:** rollback oscillates, updates amplify noise or a simpler replay/retrain baseline is consistently better.

**Output:** versioned update ledger, prequential predictions, drift/rollback log and forgetting curves.

---

# 15. D12 — Meta-learned compute-aware algorithm selection

**Question:** Can training-side task descriptors predict which model family will work on a new dataset?

## D12 dataset requirements

Use at least 40 distinct tasks from at least 4 domains if possible:
- 30 meta-training tasks;
- 5 meta-validation tasks;
- 5 untouched meta-test tasks from held-out domains.

If fewer than 30 suitable training tasks are available, D12 is exploratory only. Do not claim meta-generalization from a tiny task panel.

## D12 test cases

| Case ID | Exact condition | What it isolates |
|---|---|---|
| D12-T01 | Leave-one-dataset-out | Generalization to unseen dataset |
| D12-T02 | Leave-one-domain-out | Generalization beyond domain |
| D12-T03 | Compute budget constrained | Accuracy-cost trade-off |
| D12-T04 | Metadata-only router vs OOF-behavior router | Value of validation behavior |
| D12-T05 | Dataset identity removed / shuffled | Dataset identity leakage |

## D12 methods to run

- B0: best global model chosen across meta-training tasks.
- B1: simple transparent rules on n, d, type, missingness and cardinality.
- B2: meta-router using training-only dataset descriptors.
- M1: meta-router using descriptors + strictly OOF model behavior.
- C1: per-test-task oracle best model, upper bound only.

## D12 ablations

- metadata only;
- OOF performance only;
- metadata + OOF;
- remove dataset name/ID;
- compute cost excluded/included.

## D12 metrics and gate

Primary: regret relative to the best available model per unseen task, computed without using test labels for routing. Secondary: compute-adjusted utility, selection calibration and worst-domain regret.

**PASS:** lower regret than best-global and simple-rule baselines on untouched held-out domains, without identity leakage.

**FAIL:** gains disappear on leave-domain-out or require dataset identity/test labels.

**Output:** meta-feature schema, OOF prediction store, router model, unseen-domain results and leakage audit.

---

# 16. Exact job list and when to stop

## Wave-0 jobs

- `G0-A`: 7 integrity tests listed in Section 2.
- `G0-B`: 8 null designs + 3 effect sizes, with 2,000 null replications per design.
- `G0-C`: 6 baseline smoke cases, then expanded baseline panel.
- `G0-D`: 24-task dataset manifest across 6 regimes.

## Wave-1 screening jobs

| Job | Run these sections | Screening budget |
|---|---|---|
| D01-S | D01-T01…T05 | 8–12 tasks, 3 seeds |
| D02-S | D02-T01…T06 | 8–12 tasks, 3 seeds |
| D03-S | D03-T01…T06 | 8–12 tasks, 3 seeds |
| D04-S | D04-G01…G05 + 4 real tasks | 3 seeds |
| D05-S | D05-T01…T05 | 4 synthetic + 4–8 real, 5 seeds on real panel |
| D06-S | D06-G01…G06 | 3 stream seeds |
| D07-S | D07-T01…T06 | ≥12 dev tasks; router meta-test requires held-out tasks |
| D08-S | D08-G01…G06 + 4 real tasks | 3 seeds |
| D09-S | 8 tasks × 3 context budgets | 3 seeds |
| D10-S | D10-N01…N07 + power cases | ≥2,000 null reps/design |
| D11-S | D11-T01…T05 | 3 stream seeds |
| D12-S | D12-T01…T05 | ≥40 tasks; otherwise exploratory |

## Wave-2 development jobs

A direction's development job must not simply rerun the screen with more parameters. It must test the mechanism that best explains the screen result.

| Job | Must add |
|---|---|
| D01-D | One mechanism-specific regularizer or adapter design; compare directly with DiagScale |
| D02-D | Query/context selection theory or bias correction; test rare-class/group robustness |
| D03-D | One adaptive geometry mechanism; test approximation/scaling boundary |
| D04-D | Identifiability/sample-efficiency analysis and strongest subspace baseline |
| D05-D | Counterexample analysis and robustness to environment-label noise |
| D06-D | Shift-type misclassification and detector-delay analysis |
| D07-D | Router calibration, fallback safety and domain-held-out analysis |
| D08-D | Equation recovery stability, complexity and extrapolation analysis |
| D09-D | Compression distortion bound or selection stability; stress rare subgroups |
| D10-D | Complete theorem/proof, counterexample and implementation-alignment tests |
| D11-D | Rollback stability, memory growth and regret analysis |
| D12-D | Meta-generalization and dataset-identity leakage audit |

## Wave-3 confirmation jobs

Only 2–4 directions proceed. For each:
- freeze method, code, config and thresholds;
- use fresh datasets/domains;
- use 5–10 seeds if stochastic;
- include strongest relevant baselines;
- publish all failures;
- no further method selection after confirmation starts.

---

# 17. Required output folder and result schema

```text
research_v1/
  agent_runbook/
    AGENT_EXECUTION_RUNBOOK.md
    TEST_CASE_MATRIX.json
    DATASET_MANIFEST_TEMPLATE.csv
    RESULT_SCHEMA.json
  jobs/
    G0-A/ ... G0-D/
    D01-S/ ... D12-S/
    D01-D/ ... D12-D/
    D01-C/ ... D12-C/
  results/
    positive/
    negative/
    inconclusive/
    implementation_failures/
  reports/
    WAVE0_REPORT.md
    WAVE1_SCREENING_REPORT.md
    DIRECTION_DECISIONS.md
    CONFIRMATION_REPORT.md
```

Every result row must include:
`job_id`, `direction_id`, `test_case_id`, `hypothesis_id`, `status`, `commit_sha`, `code_hash`, `environment_hash`, `model_name`, `checkpoint_hash`, `license_id`, `dataset_id`, `dataset_hash`, `split_hash`, `grouping_rule`, `seed`, `primary_metric`, `primary_value`, `baseline_value`, `effect`, `ci_low`, `ci_high`, `runtime_fit_s`, `runtime_predict_s`, `peak_ram_mb`, `peak_vram_mb`, `artifact_uri`, `notes`.

For every test case, save:
- config file;
- exact command;
- stdout/stderr log;
- per-example predictions where permitted;
- aggregate metrics;
- plots;
- code/config/data/split hashes;
- short interpretation: supported, not supported, refuted, inconclusive or implementation failure.

---

# 18. Agent's required decision report after each screen

For every Dxx-S, the Agent must answer exactly:

1. What hypothesis was tested?
2. Which test cases actually ran? Which were skipped, and why?
3. Did all baselines run on identical splits?
4. What was the primary effect at dataset level?
5. What were the 95% intervals and multiplicity correction?
6. Did the result survive group/temporal/rare-class stress tests?
7. Which ablation identifies the mechanism?
8. What is the strongest negative result?
9. Is the result a scientific failure, implementation failure or inconclusive?
10. Pass, fail or inconclusive under the registered gate?
11. If pass: what single next experiment in Dxx-D most efficiently distinguishes the remaining explanations?
12. If fail: which descendants of this direction are stopped? (Only this direction.)

Do not write “promising” without an effect size, uncertainty interval and named test case.

---

# 19. Agent start prompt — copy/paste

You are the Coding Agent responsible for ECG Research Master Plan V1.0 and Agent Execution Runbook V1.1.

Read `README_AGENT.md`, `RESEARCH_MASTER_PLAN.md`, `AGENT_EXECUTION_RUNBOOK.md`, `ROOT_CAUSE_AUDIT.md`, `PRIOR_ART.md`, `HYPOTHESES.md`, `TEST_CASE_MATRIX.json`, `EXECUTION_PLAN.yaml` and `EXPERIMENT_REGISTRY.json`.

First verify the repository commit and historical stopped-loop status. Do not modify the historical branch or restart the old orchestration loop without explicit owner approval.

Execute Wave 0 exactly as specified. After Wave 0 passes, execute the 12 independent Wave-1 screening jobs and their named test cases. Use the registered baselines, controls, splits, metrics, seeds and gates. Do not add unregistered hyperparameter grids. Run one smoke test before each full direction screen.

When a direction passes its own screen, start its Wave-2 development job immediately; do not wait for unrelated directions. When a direction fails, stop only that direction's descendants and preserve the negative result.

Maintain complete provenance and result artifacts. After every screen, write the 12-point decision report in Section 18. Never claim novelty, SOTA or confirmation from screening evidence. Only the selected 2–4 directions may enter fresh Wave-3 confirmation.

The objective is not to make EGC look successful. The objective is to discover which independent scientific mechanisms survive rigorous tests, and to reject those that do not.

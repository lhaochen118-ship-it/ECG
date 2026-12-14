
# ECG — RADICAL RESEARCH MASTER PLAN V1.0
## Root-Cause Reassessment, Independent Research Directions & Execution Blueprint

**Repository:** https://github.com/lhaochen118-ship-it/ECG  
**Audited branch:** `claude/egc-stronger-memory`  
**Audited commit:** `9e3a996933f4d11f1589a1728bf876bcf7daed33`  
**Audit date:** 12 December 2026  
**Research scope:** EGC/ECL, tabular prediction, memory, structural learning, test-time adaptation, OOD generalization and statistical validation.

> **Purpose.** This is a research plan for an independent Coding Agent. It is not a claim that any proposed direction has already been implemented or validated. No new experiment is reported as completed in this document.

---

# 0. Executive Decision

## 0.1 Main conclusion

The current EGC v2.0 formulation should **not** be treated as the default path toward a generally superior tabular learner. Its central idea—combine a fast memory system with a slower structural learner, and certify changes using an anytime-valid evidence process—is scientifically interesting, but the current implementation has not demonstrated competitive performance against strong tabular foundation models.

The evidence supports a narrower conclusion:

1. The current isotropic RBF kernel memory is a weak base predictor on many real tabular tasks.
2. The existing candidate library does not reliably discover the residual structure needed to improve a strong TFM.
3. The current experiments do not establish that the TFM residual is universally unlearnable; they establish that the tested EGC candidate set and protocol rarely found a useful correction.
4. The statistical evaluation pipeline has identifiable validity and reproducibility defects that must be repaired before new claims are made.
5. The comparison landscape is stale: TabPFN-3.5, Kumo Tabular, LimiX-2 and BeyondArena appeared after or around the repository's earlier benchmark work.

**Recommendation:** preserve EGC v2.0 as a baseline and research artifact, but do not make “improve EGC by tuning RBF” the central research strategy. Launch a breadth-first portfolio of independent directions. Let evidence select the eventual paper direction.

## 0.2 Three strategic outcomes remain open

- **Track A — New predictive method:** discover a representation, memory, mechanism learner or adaptation strategy that genuinely improves prediction in a clearly defined regime.
- **Track B — Robustness/generalization method:** target grouped, temporal, high-dimensional, high-cardinality or distribution-shifted data where IID tabular benchmarks conceal failure.
- **Track C — Statistical methodology:** develop a defensible certification/evaluation protocol for adaptive model augmentation under grouped or dependent observations.

These tracks are not a serial chain. Failure of A must not block B or C.

## 0.3 What this plan does not promise

No research plan can guarantee acceptance at NeurIPS or any other venue. A successful paper requires a real contribution, correct theory where claimed, strong baselines, fresh evaluation data, reproducibility and a clear distinction from prior art. This plan maximizes the chance of finding a defensible contribution; it does not guarantee an outcome.

---

# 1. Repository Forensic Audit

## 1.1 Repository state

The audited branch is `claude/egc-stronger-memory`, commit `9e3a996933f4d11f1589a1728bf876bcf7daed33`. The `main` branch is not the research implementation branch; its README is effectively a stub. The research branch contains 708 tree entries.

Top-level inventory:

| Area | Entries | Role |
|---|---:|---|
| `knowledge/` | 295 | Research and operational knowledge |
| `results/` | 252 | Experiment rows, summaries, gates and raw artifacts |
| `assets/` | 48 | Frozen datasets and related assets |
| `experiments/` | 39 | Job definitions and runner |
| `ecl/` | 19 | ECL/EGC implementation and reference code |
| `docs/` | 19 | Plans, handoff and operational documentation |
| `tests/` | 9 | Unit, equivalence and integration tests |
| `bench/` | 9 | Dataset processing, statistics and benchmark lists |
| `ops/` | 8 | Job orchestration, merging and claim audit |
| `state/` | 4 | State and decision records |
| `configs/` | 2 | Runtime configuration |

The tree contains 159 Python files, 158 Markdown files, 90 JSON files, 74 JSONL files and 46 NPZ datasets. The count includes inherited knowledge and historical experiment artifacts, not just active EGC source code.

## 1.2 Main components inspected

The audit focused on the implementation and evidence that determine the research direction:

- `ecl/egc.py`, `ecl/core.py`, `ecl/candidates.py`, `ecl/evalue.py`, `ecl/losses.py`
- `ecl/egc_clf.py`, `ecl/egc_tfm.py`, `ecl/egc_tfm_clf.py`, `ecl/egc_tfm_clf_offset.py`, `ecl/memory_tfm.py`
- `ecl/_reference/` and `tests/test_equivalence.py`
- `bench/datasets.py`, `bench/tabarena.py`, `bench/stats.py`, dataset manifests and frozen benchmark lists
- Critical experiment definitions and reports for J2.1, J2.1c, J3.1 and J3.4
- `CLAUDE.md`, `docs/HANDOFF.md`, `docs/DIRECTION_B_STRONGER_MEMORY.md`, `docs/plan/RESEARCH_MASTER_PLAN.md`, `docs/plan/RESEARCH_IDEAS.md`, `docs/plan/HYPOTHESES.md`, `docs/plan/ALGORITHM_SPECIFICATION.md`
- `state/STATE.md`, `state/DECISIONS.md`, `docs/OPS_PLAYBOOK.md` and `ops/claims_audit.py`

The experiment scripts and result tree were inventoried. The primary job definitions and the consolidated experiment status were inspected. The 46 binary NPZ assets were not all loaded and recomputed in this audit; their manifests, preprocessing code and published summaries were inspected instead. This distinction matters: this is a code-and-evidence audit, not a fresh full rerun of all 708 entries.

## 1.3 Operational boundary

The repository explicitly records D-014: the research loop is stopped after G2/G3 failed. `CLAUDE.md` says not to restart the loop unless the project owner requests it. Therefore:

- No Kaggle loop was restarted.
- No queued or running kernel was cancelled.
- No source file was modified.
- No GitHub branch was changed or committed.
- No new experiment result is represented as completed.

The deliverables are a proposed research plan and handoff package for review. Implementing a new research direction or restarting the experiment loop requires the owner's approval.

---

# 2. Current Method: What EGC Actually Does

## 2.1 Core decomposition

At a high level, EGC predicts with a fast memory component and a slower structural component:

\[
u(x)=G(x)+F(x;X_S,y_S-G(X_S)).
\]

Here:

- \(F\) is a memory or in-context learner.
- \(G\) is a structural predictor assembled from candidate blocks.
- \(S\) is the training/proposal partition.
- \(V\) is a separate validation/certification partition.

For a linear smoother memory \(F\), adding a block \(h\) changes the combined predictor by a residualized increment:

\[
\Delta(x)=h(x)-W h(x).
\]

The intended interpretation is that only the part of a proposed structure not already represented by memory should count as new information.

The ECL engine evaluates bounded loss improvements on \(V\) with an e-process and multiple-testing correction. The intent is to prevent adaptive selection of many candidate blocks from silently overfitting the validation data.

## 2.2 Current memory implementation

The kernel implementation uses standardized numeric inputs, an isotropic RBF kernel, a median-distance bandwidth heuristic, and kernel ridge regression with a small LOO-based regularization grid. It uses dense kernel/eigendecomposition machinery.

This is a useful baseline, but it is not a universal memory model for heterogeneous tabular data. In particular, one-hot rare categories, ordinal-coded categories, missingness patterns, high-cardinality fields, mixed feature types and local anisotropy can all make a single isotropic geometry inappropriate.

## 2.3 Current structural learner

The default scientific configuration uses the additive candidate family:

- CONST
- LIN
- SHAPE
- PAIR

The codebase also contains other candidate types such as TREE, GBLOCK and RFF, but their existence in `candidates.py` does not mean they were part of the default registered experiment family. The default config and experiment provenance must be treated as the source of truth.

The current PAIR construction is limited and depends on a shortlist of features. This creates a restricted hypothesis class: it can miss pure interactions, rotated low-dimensional mechanisms, higher-order interactions and structure that is not aligned with individual input coordinates.

## 2.4 Certification target and prediction target

The regression implementation uses Huber loss in important proposal/certification paths, while headline benchmark reporting uses RMSE. A guarantee for Huber risk is not automatically a guarantee for RMSE. Future claims must either:

1. certify a bounded loss that directly matches the target estimand, or
2. report the guarantee only for the loss actually certified and treat RMSE as a separate empirical outcome.

The `refit()` predictor uses \(S\cup V\). It must not be described as retaining the original S/V certification guarantee unless a separate valid protocol proves that claim.

---

# 3. Evidence Ledger: What the Existing Results Do and Do Not Establish

## 3.1 Key results

| Evidence | Observed result | Correct interpretation |
|---|---|---|
| J1.1 | E-process null simulations passed the registered IID cases | Supports the tested IID calibration cases; not arbitrary dependence |
| J1.2 | 0/600 false consolidations in the registered null/redundancy cases | Supports the tested protocol and assumptions |
| J1.3 | Certified steps were not monotone in noise level | Go-CLS monotonicity claim not supported |
| J1.4 | Novelty/familiarity gate worsened extrapolation by about 2.1–2.9% in tested shifts | Do not use this novelty gate as a default improvement |
| J1.5 | EGC was not worse than its own memory on 6/6 tested regression sets; HGB comparison failed on 3/6 | Does not establish competitiveness with strong models |
| J2.1 | Kernel EGC significantly lost to TabICLv2 on 17/20 development datasets | Strong evidence against kernel EGC as the primary general-purpose predictor |
| J3.2 | Kernel EGC lost to TabICLv2 on 9/10 holdout datasets; EGC-TFM also lost on most | Current system did not establish SOTA competitiveness |
| J3.1 | Duplicate stress case had false consolidation rate 0.175 > 0.096 | The duplicated rows violate the IID/S–V independence premise; not a clean counterexample to the IID theorem |
| J3.4 | 26/26 kernel failures classified as MEM-KERNEL by a diagnostic | Strong diagnostic signal, not a causal proof that all failures are due to memory |
| J2.1c | 121/123 units had zero certified steps | Current candidate set rarely improves the fixed stock-TFM logit on these tasks |
| J2.8x | Dense kernel EGC reached 119 GB at n=50k; TFM path was much faster | Current exact kernel route does not scale economically |
| J3.3 | Version gaps and comparison-key bugs were found | Historical result comparisons need provenance repair |

## 3.2 Critical nuance: “0/7” is not seven independent refutations

The J3.7 script reports 0/7 publication-level claims supported. The handoff itself documents important limitations:

- C1 is confounded by the duplicate scenario violating IID assumptions.
- C5 is mapped to a job that does not directly test the novelty-gate claim.
- C3 combines claims with different evidence.
- C6 and C7 correspond to hypotheses that are mixed or inconclusive under their registered criteria.
- The script's label “REFUTED / NOT SUPPORTED” merges distinct scientific states.

Therefore, the correct conclusion is **the registered publication claims were not established**. It is not correct to say that seven independent hypotheses were all conclusively disproved.

## 3.3 Critical nuance: J3.4 is diagnostic, not causal proof

The 26/26 MEM-KERNEL label is based on a diagnostic comparison involving a stronger residual learner and thresholds. The handoff explicitly records that:

- some auxiliary labels conflict with EGC's own measured capture;
- the “memory part + consolidation part” decomposition is not an algebraic identity;
- the diagnostic sample size and evaluation regimes do not always match J2.1;
- the analysis is partly post hoc.

It is a strong reason to investigate memory quality. It is not enough to conclude that replacing the kernel will automatically make EGC competitive.

## 3.4 The TFM residual question remains open

J2.1c used the stock TFM classifier logit as a fixed offset and still obtained zero certified steps on 121/123 units. This is evidence that the current structural candidate library found almost no safe incremental value in the tested IID settings.

However, the repository also contains a fake weak-base test in which the offset classifier does find steps when the base model misses a known signal. This confirms that the implementation can, in principle, add structure when the base is sufficiently weak. It does not establish that the current candidate library can discover useful residuals from strong real-world TFMs.

**Research implication:** stop assuming “TFM residuals are learnable” and stop assuming “TFM residuals are unlearnable.” Design tests that separate residual signal absence, candidate-library misspecification, validation power limitations and distribution-regime mismatch.

---

# 4. Root-Cause Analysis

## RC-01 — Memory geometry is too restrictive

**Evidence:** `KernelMemory` uses a single isotropic RBF geometry after standardization. J2.1 shows kernel EGC losing to TabICLv2 on 17/20 dev tasks. J3.4 labels all 26 kernel failures MEM-KERNEL.

**Mechanism:** a single Euclidean geometry treats all dimensions as commensurate and smooths globally. It cannot naturally encode categorical equivalence, feature-specific relevance, missingness semantics, local anisotropy or heterogeneous interaction scales.

**Impact:** the fast system is a weak comparator. Structural consolidation may improve it while the total system remains inferior to a strong TFM.

**Confidence:** high that this is a major limitation; medium that it explains every observed failure.

## RC-02 — The structural hypothesis class is too narrow

**Evidence:** the default family is CONST/LIN/SHAPE/PAIR. J2.7 component precision is only 0.29–0.40. The pair shortlist is restricted. The handoff notes cases where residual structure appears outside the default library.

**Mechanism:** axis-aligned univariate/pairwise blocks cannot represent rotated ridge functions, pure XOR-like interactions, sparse high-order interactions or general low-dimensional latent mechanisms.

**Impact:** even a good memory may leave residual structure that the candidate library cannot express.

**Confidence:** high that the library is restricted; the size of its effect on real benchmark failure remains unquantified.

## RC-03 — No demonstrated complementarity with strong TFMs

**Evidence:** J2.1c has 121/123 zero-step units; J2.1 EGC-TFM is close to TabICLv2 but rarely improves meaningfully.

**Mechanism:** a strong base model may leave little predictable residual signal under IID evaluation. Alternatively, the residual may be structured but not captured by the current candidate class, or the certificate may have insufficient power.

**Impact:** the central “memory + consolidation” advantage is not established on the current tasks.

**Confidence:** high that current complementarity is weak on the tested tasks; low that this is universal across shifts, high-dimensional regimes or new TFM backbones.

## RC-04 — Duplicate and grouped observations violate the row-IID validation protocol

**Evidence:** J3.1 duplicates are repeated rows generated from paired underlying samples. The handoff states that these are not IID and can appear on both S and V.

**Mechanism:** row-level splitting can place near-identical or identical observations on both sides. The validation observations are not independent of the proposal/reference sample in the way required by the proof.

**Impact:** false consolidation can occur even when the IID theorem is correct under its assumptions.

**Required fix:** split at the duplicate/group/entity level and define the estimand at the group or row level explicitly.

## RC-05 — Small-cell bootstrap creates unreliable significance claims

**Evidence:** `bench/stats.py::boot_ci` is used on very small collections of regimes/splits. The handoff records false-positive rates of 25%, 13% and 11% for 3, 6 and 9 cells in its simulation audit.

**Mechanism:** resampling a tiny set of correlated cells does not create independent information. Repeated folds and regimes may share training data and test observations.

**Impact:** marginal wins/losses and “significance” can be artifacts of the inferential unit.

**Required fix:** use datasets or independent groups as the primary inferential unit; treat seeds/splits as nested repeated measurements; use a predeclared paired hierarchical or randomization procedure.

## RC-06 — The benchmark no longer represents the frontier

**Evidence:** the repository's central comparison is TabICLv2. Since then, TabPFN-3.5, Kumo Tabular and LimiX-2 have been released, and BeyondArena evaluates IID, grouped and temporal settings across 142 datasets.

**Mechanism:** benchmark selection and baselines have moved. A method that is competitive with one 2026 backbone on a small IID subset may not be competitive with current models or on realistic non-IID tasks.

**Impact:** prior claims about state of the art or generality are stale.

**Required fix:** refresh baselines and benchmark regimes before selecting a paper direction.

## RC-07 — Preprocessing is not semantically neutral

**Evidence:** `bench/datasets.py` one-hot encodes nominal features; `bench/tabarena.py` ordinal-codes nominal/string columns to preserve d≤200. The kernel memory consumes the resulting numeric matrix and does not receive a native typed-feature schema.

**Mechanism:** ordinal coding can impose an artificial order; one-hot plus z-score can distort rare categories; missing values imputed to a standardized zero can erase missingness information. Model-specific native categorical handling may differ from the kernel's representation.

**Impact:** performance differences may reflect preprocessing compatibility as well as learning algorithms.

**Required fix:** store raw typed data and use model-appropriate, train-only preprocessing pipelines. Keep the task split fixed across methods, not necessarily the identical encoded matrix.

## RC-08 — Loss and reported metric are not fully aligned

**Evidence:** Huber loss is used in EGC regression certification, while RMSE is a headline metric.

**Mechanism:** improvement in one risk does not imply improvement in another.

**Impact:** “safe improvement” claims must be restricted to the certified loss unless a bridge is proved.

**Required fix:** define one primary estimand per job and certify the bounded version of that estimand, or explicitly separate theoretical and empirical claims.

## RC-09 — Reproducibility and provenance are not yet strong enough

**Evidence:** J3.3 records version gaps; the reducer/comparator had bugs in time fields, unit keys and module-version tracking; the handoff notes that `tests/test_memory_tfm.py` is referenced but missing.

**Mechanism:** outputs can be compared across different code or runtime versions; missing integration tests leave the real batched TFM path less verified than the fake-memory tests suggest.

**Impact:** small numerical differences and claims of equivalence may be misclassified.

**Required fix:** immutable commit + environment lock + model checkpoint hash + dataset hash + full code provenance per result. Add real TFM batch-equivalence tests.

## RC-10 — The novelty gate is not a useful default

**Evidence:** J1.4 found the familiarity/novelty gate worsened extrapolation by approximately 2.1–2.9% in tested shifts; D-004 disabled it.

**Mechanism:** similarity to the training support is not a reliable proxy for whether the model's prediction is trustworthy or whether a structural correction is useful.

**Impact:** novelty should not be treated as a universal uncertainty or extrapolation detector.

**Required fix:** use calibrated uncertainty, local error estimates, density-ratio diagnostics or explicit shift detection, each validated for its own estimand.

## RC-11 — The step cap and computational cost need a principled treatment

**Evidence:** the handoff notes `max_steps=32` is reached in several experiments. Dense kernel EGC scales poorly; J2.8x records 119 GB at n=50k.

**Mechanism:** a fixed step cap can truncate the learning path; dense kernel methods become expensive in both memory and compute.

**Impact:** observed learning curves may be censored, and runtime may erase any accuracy benefit.

**Required fix:** separate path-depth diagnostics from evidence gates; use scalable approximations only after equivalence/accuracy checks; report total wall-clock and peak memory.

## RC-12 — Current claims mix predictor guarantees and post-refit results

**Evidence:** the certified predictor is based on the S/V split; the default refit uses S∪V and is explicitly not certified.

**Mechanism:** refitting on validation labels changes the predictor after the certificate was evaluated.

**Impact:** empirical refit gains cannot be presented as covered by the original certificate.

**Required fix:** maintain separate artifacts and result columns: `certified_predictor`, `refit_predictor`, and `unmodified_base`.

---

# 5. Research Principles and Experimental Contract

1. **Independent directions first.** Each direction gets its own hypothesis, screen, gate and continuation decision.
2. **No single-point dependency.** Failure of one direction must not stop the others.
3. **No hyperparameter spam.** At most three predeclared levels for a primary hyperparameter in screening. Expand only after a mechanism is supported.
4. **Every job answers a question.** No job is run solely to produce more rows or fill a table.
5. **No test-set adaptation.** Holdout data is accessed only after protocol, code and thresholds are frozen.
6. **Negative results are first-class.** Keep all failed jobs, hashes, logs and decision rationales.
7. **Distinguish implementation failure from scientific failure.** First verify the implementation, then interpret the result.
8. **No novelty by naming.** Every method must be compared against the nearest prior art.
9. **No guarantee beyond assumptions.** State IID, exchangeability, group-independence, boundedness and stationarity assumptions explicitly.
10. **No claim inflation.** A non-significant difference is not equivalence; zero steps are not proof of no residual signal; a diagnostic label is not a causal explanation.
11. **Use dataset-level inference.** Folds, seeds and regimes are nested observations, not automatically independent samples.
12. **Keep EGC as a baseline, not a protected design.** It can be modified, simplified or replaced.

---

# 6. Independent Research Directions — Breadth-First Portfolio

The following 12 directions are intentionally separated by their primary mechanism. They are not stages in one chain. Each can be screened and rejected without affecting the others.

## D01 — Model-Native, Parameter-Efficient TFM Adaptation

**Question:** Can a strong pretrained tabular model adapt to the target task with a tiny, well-regularized update rather than adding an external structural learner?

**Hypothesis:** A small update to query-key similarity or attention scaling can improve task-specific fit in selected regimes while preserving most of the pretrained prior.

**Mechanism:** Start from zero-initialized adapters so the frozen model is recovered exactly at initialization. Compare the published DiagScale method as a baseline, then test a distinct extension: hierarchical shrinkage across layers/heads and a low-rank task adapter selected only by inner training-side validation.

\[
\min_\delta \; \widehat R_{S_{\rm inner}}(f_{\theta,\delta})
+\lambda_1\|\delta\|_1+\lambda_2\|\delta\|_2^2.
\]

**Prior-art warning:** DiagScale already studies query-key similarity updates across TabPFN-3, TabICLv2 and TabFM, reporting +82 Elo on TabICLv2 and +26 Elo on TabPFN-3 in its benchmark setup. Simply reimplementing DiagScale is not novel. The research contribution, if any, must be a new regularization, regime-aware adaptation rule, reliable stopping method or demonstrated generalization boundary.

**Screen:** Compare frozen backbone, published DiagScale, low-rank adapter and hierarchical-shrinkage adapter on 12 predeclared tasks spanning IID, grouped and temporal regimes. Use 3 seeds for screening, one shared learning-rate recipe and no test-set tuning.

**Gate:** Continue only if the new extension improves the target regime beyond the published adaptation baseline with a dataset-level interval that excludes zero, or is non-inferior within 1% while reducing adaptation cost by at least 2×.

**Failure modes:** overfitting tiny S; model-specific adapter incompatibility; catastrophic calibration change; adaptation cost exceeds benefit.

**Independence:** does not require EGC, kernel memory or symbolic discovery.

## D02 — Query-Conditioned Context Retrieval with Diversity and Coverage Constraints

**Question:** Can the model be given a better context set for each query without distorting class proportions or repeatedly selecting the same examples?

**Hypothesis:** Attention-guided relevance alone is insufficient. A retrieval objective that balances relevance, diversity, label support and group coverage can produce more stable context sets.

\[
C(x)=\arg\max_{C\subseteq S,\;|C|\le m}
\left[\sum_{i\in C}a_i(x)
-\lambda\,\mathrm{Redundancy}(C)
-\mu\,\mathrm{Imbalance}(C)\right].
\]

**Prior-art warning:** LoCalPFN and recent test-time-compute work already study retrieval/context construction. The repository's older I13/context-selection and stronger-memory proposals also overlap. Treat those as existing hypotheses, not new contributions. Attention-guided retrieval has mixed effects and a documented failure where selected contexts distort class composition. Novelty cannot be “retrieve nearest neighbors.”

**Screen:** On 12 tasks, compare full context, matched random context, nearest-neighbor context, attention context and diversity/label-constrained context. Add a large-table test with at least one rare-class regime. Record selected-row overlap, class proportions, group proportions and query-to-context concentration.

**Gate:** Continue only if the constrained method improves over both matched random retrieval and the strongest existing retrieval baseline on a predeclared target regime, without a severe failure on rare classes.

**Failure modes:** selection bias; context class imbalance; duplicate concentration; query-batch dependence; overhead dominates.

**Independence:** can be evaluated with a frozen TFM and does not need EGC.

## D03 — Typed, Multi-Scale, Task-Adaptive Memory Geometry

**Question:** Can memory become competitive by learning a geometry that respects numeric, categorical, missingness and local-scale structure?

**Hypothesis:** One isotropic RBF over a flattened numeric matrix is too restrictive. A typed multi-kernel representation can better match heterogeneous tabular similarity.

\[
K(x,x')=\sum_{v=1}^{V}\pi_v K_v(x,x'),\qquad
K_v=K_{\rm num}^{(v)}K_{\rm cat}^{(v)}K_{\rm miss}^{(v)}.
\]

Candidate views: robust rank/coplanar numeric distance, ARD numeric distance, categorical Hamming/Gower distance, missingness-pattern similarity and a local adaptive scale. Learn mixture weights using S-only cross-fitting.

**Prior-art warning:** rank kernels, ARD kernels, Gower distances, adaptive kernel learning and RFM/AGOP are established. The repository's earlier I09 and stronger-memory backlog also overlap with parts of this direction. This is valuable engineering/scientific screening, but a paper needs a new geometric principle or a demonstrably new generalization result.

**Screen:** Compare current RBF, one typed mixed kernel and one adaptive multi-scale kernel. Use the same raw split but model-appropriate encoders. Test n=500 and n=5,000 on 12 datasets; use Nyström only as a separately measured approximation.

**Gate:** Continue if it reduces at least 25% of the current kernel-to-best-baseline error gap on the predeclared target regime and remains within a 3× runtime budget.

**Failure modes:** metric overfit; high-cardinality sparsity; poor bandwidth selection; kernel approximation error.

**Independence:** does not depend on a structural G component.

## D04 — Latent Low-Dimensional Mechanism Discovery

**Question:** Can the target be explained by a low-dimensional latent mechanism that is invisible to axis-aligned additive blocks?

**Hypothesis:** Some tasks satisfy approximately \(f(x)=g(B^\top x)\), with \(B\in\mathbb R^{d\times r}\), \(r\ll d\). Learning the relevant subspace may recover interactions and rotated mechanisms that coordinate-wise candidate blocks miss.

\[
f(x)=g(B^\top x)+\epsilon,\qquad B^\top B=I_r.
\]

**Mechanisms to compare:** sparse projection pursuit; multi-index regression; sliced inverse regression; gradient-outer-product/AGOP-inspired metric learning; a compact neural directional model. The method must not be limited to one mechanism estimator.

**Screen:** Synthetic generators must include rotated additive functions, XOR/pure interactions, multiplicative mechanisms, sparse high-order terms and nuisance dimensions. Then evaluate on 8 untouched high-dimensional real datasets. Measure predictive risk and subspace recovery (principal angles) where the true B is known.

**Gate:** Continue if the method beats strong tree/MLP baselines on at least one predeclared high-dimensional regime and recovers the latent subspace substantially better than chance across multiple seeds.

**Failure modes:** non-identifiability; weak gradients; correlated nuisance variables; insufficient sample size; local minima.

**Independence:** does not need TFM adaptation, EGC or retrieval.

## D05 — Cross-Environment Invariant Mechanism Learning

**Question:** Can a predictor learn mechanisms that remain stable across hospitals, regions, devices, time periods or other environments?

**Hypothesis:** When the relationship between features and outcome contains stable components and environment-specific shortcuts, explicitly penalizing environment-specific reliance can improve worst-environment generalization.

A baseline objective is:

\[
\min_f \sum_e R_e(f)+\lambda\,\mathrm{Var}_e(R_e(f)),
\]

with group-DRO and invariant-prediction baselines included. A new method must be compared to these rather than merely renamed.

**Screen:** Use datasets with genuine environment/group labels. Hold out entire environments, not random rows. Include temporal and grouped splits from BeyondArena/DataFoundry where licensing and access allow. Report average and worst-environment loss.

**Gate:** Continue if worst-environment risk improves by at least 5% against the strongest tuned baseline on multiple independent datasets, without an unacceptable average-risk penalty.

**Failure modes:** environment labels are proxies; too few environments; hidden confounding; no invariant predictor exists.

**Independence:** learns stable structure from environments and does not depend on D01–D04.

## D06 — Shift-Aware Online Adaptation and Risk Control

**Question:** Can a deployed learner detect and respond to covariate, label or concept drift without repeatedly retraining blindly?

**Hypothesis:** Separate shift detection, predictive adaptation and uncertainty recalibration. Use density-ratio weighting only when its assumptions are defensible, and distinguish covariate shift from concept drift.

\[
R_t(f)=\mathbb E_{P_0}\left[w_t(X)\ell(Y,f(X))\right],
\quad w_t(x)=\frac{p_t(x)}{p_0(x)}.
\]

Candidate components: prequential change-point detection, bounded density-ratio estimation, online calibration, conformal risk control and controlled model update/rollback.

**Screen:** Create predeclared streams with covariate shift, label shift, concept drift and abrupt regime changes. Compare static predictor, periodic retraining, online adaptation and adaptation plus calibration.

**Gate:** Continue if the method reduces prequential cumulative loss by at least 5% in a defined shift regime while maintaining its registered coverage/false-alarm target.

**Failure modes:** ratio explosion; delayed detection; feedback loops; adaptation to transient noise; non-stationary labels.

**Independence:** does not require cross-environment invariant learning.

## D07 — Uncertainty- and Disagreement-Driven Mixture of Specialists

**Question:** Can the system route each task or query to the predictor most likely to work, instead of assuming one model family is universally best?

**Hypothesis:** TFM, GBDT, local memory and structural models have complementary failure regimes. A router trained on out-of-fold predictions and metadata may identify when each expert is reliable.

\[
\hat f(x)=\sum_{k=1}^{K}\pi_k(z(x),u_k(x))f_k(x),
\quad \sum_k\pi_k=1.
\]

Use a simple fallback-to-best-expert rule as a baseline. Train the router only on OOF predictions; never fit it on the final test predictions.

**Screen:** Experts: TabICLv2, TabPFN-3.5 where license permits, Kumo, CatBoost/LightGBM and one local/structural model. Compare fixed average, greedy ensemble, dataset-level selector and query-level router.

**Gate:** Continue only if the router beats the best fixed expert on fresh datasets and does not cause a statistically or practically important degradation on the worst-performing subgroup.

**Failure modes:** router overfit; model disagreement is not uncertainty; validation leakage; expert correlations reduce diversity.

**Independence:** no EGC gate or special memory architecture is required.

## D08 — Symbolic/Programmatic Mechanism Discovery with Complexity Control

**Question:** Can explicit equations or programs be discovered where a compact mechanism explains the target better than black-box prediction alone?

**Hypothesis:** A structured search over equations with complexity, dimensional and domain constraints can recover interpretable mechanisms, provided model selection is separated from final evaluation.

\[
p^*=\arg\min_{p\in\mathcal P}
\widehat R_{\rm crossfit}(p)+\lambda L(p)
+\mu\,\mathrm{ConstraintViolation}(p).
\]

**Prior-art warning:** symbolic regression is a mature and rapidly moving field. PySR, AI Feynman, sparse regression, LLM-SR and 2026 methods such as SymBOL must be included where appropriate. A generic “LLM proposes equations, validation selects them” pipeline is not novel.

**Screen:** Use equation-recovery benchmarks with known ground truth, then 4 real scientific/engineering datasets with explicit units or domain constraints. Compare equation recovery, predictive risk, complexity and stability across seeds.

**Gate:** Continue only if the method improves equation recovery or stability over strong symbolic-regression baselines, not merely predictive error.

**Failure modes:** search explosion; symbolic-numeric mismatch; spurious equations; leakage from benchmark familiarity; high-dimensional scaling.

**Independence:** no TFM or EGC component is needed.

## D09 — Predictive Memory Compression and Sufficient-Context Distillation

**Question:** Can a large context/memory be compressed into a small predictive state while preserving the information needed for future queries?

**Hypothesis:** A carefully selected support set or predictive coreset can retain most of the base model's performance at a fraction of context and memory cost.

\[
C^*=\arg\min_{C\subset S,\ |C|\le m}
D\!\left(P_F(\cdot\mid S),P_F(\cdot\mid C)\right)
+\lambda\,\mathrm{Cost}(C).
\]

Compare random subset, k-center, leverage/coreset selection, diversity-aware retrieval and learned support-set compression. Do not use teacher outputs for distillation if the model license prohibits it.

**Screen:** Evaluate 10%, 25% and 50% context budgets on 8 large tasks. Measure prediction loss, calibration, context size, latency and memory.

**Gate:** Continue if a compressed state retains at least 99% of full-context performance at 25–30% of context cost on multiple datasets.

**Failure modes:** rare-event loss; compression bias; distribution shift; expensive selection; license restrictions on teacher outputs.

**Independence:** can be tested on a frozen model without any structural consolidation.

## D10 — Cluster-Aware Anytime-Valid Certification and Evaluation

**Question:** Can evidence-gated model augmentation remain valid when observations are grouped, duplicated or adaptively selected?

**Hypothesis:** The current row-level e-process should be replaced or complemented by a protocol whose independent unit matches the sampling design. For independent groups, aggregate bounded losses within group and run the sequential process across groups.

\[
E_t=\prod_{g=1}^{t}(1+\lambda Z_g),\qquad
\mathbb E[Z_g\mid\mathcal F_{g-1}]\le 0,\quad Z_g\ge -1.
\]

For grouped data, the guarantee is over independent groups, not arbitrary correlated rows. For temporal dependence, a new conditional/mixing assumption and proof are required; do not reuse the IID theorem.

**Screen:** Simulate IID rows, exact duplicates, grouped clusters, repeated entities, class-stratified splits and temporal blocks. Compare row split, group split, group-level betting and appropriate fold-dependence-aware evaluation.

**Gate:** The null rejection rate must remain within a predeclared Monte Carlo tolerance across the registered dependence designs, and power must be reported against alternatives. Any guarantee must match the actual data-generating assumptions.

**Prior-art warning:** e-processes, exchangeability testing, cluster inference and SHARP-style CV designs already exist. The contribution must be a precise new theorem/protocol, not simply “use group split.”

**Independence:** this is a statistical methodology track; it does not depend on any predictive direction.

## D11 — Continual Learning with Reversible Memory Updates

**Question:** Can a learner update persistent knowledge as the data stream changes, while detecting when previously consolidated information becomes harmful?

**Hypothesis:** Reversible updates with explicit drift evidence can reduce forgetting relative to irreversible accumulation or periodic full retraining.

**Mechanism:** Maintain a versioned memory state and update ledger. Each update has a predeclared evidence criterion, a drift monitor and a rollback path. Compare full retrain, online update, replay, regularization and reversible update.

**Screen:** Use class-incremental, covariate-shift and concept-drift streams. Measure prequential risk, backward transfer, forgetting, adaptation delay and rollback frequency.

**Gate:** Continue if the method reduces cumulative prequential loss and forgetting under at least two distinct stream regimes, with false rollback controlled.

**Failure modes:** drift detector lag; catastrophic rollback; non-stationary labels; memory growth; repeated false alarms.

**Independence:** can be built without the current EGC architecture.

## D12 — Meta-Learned, Compute-Aware Algorithm Selection

**Question:** Can the best algorithm be selected from task descriptors and training-side evidence rather than assuming one learner should win everywhere?

**Hypothesis:** Dataset size, dimension, feature types, missingness, group structure, drift, label noise and OOF behavior contain information about which model family is likely to perform well.

\[
a^*(D)=\arg\min_{a\in\mathcal A}
\mathbb E[R_a\mid m(D)]+\lambda\,C(a,D).
\]

**Screen:** Build meta-features from training data only. Train a router on a set of development datasets and evaluate leave-one-dataset-out and leave-one-domain-out. Compare best single model, simple rule-based selection and meta-learned selection.

**Gate:** Continue only if the router improves average risk or compute-adjusted utility on unseen datasets and does not rely on dataset identity leakage.

**Failure modes:** too few meta-training tasks; dataset leakage; benchmark-specific overfit; unstable model rankings.

**Independence:** no EGC, retrieval or TFM adaptation is required.

---

# 7. Initial Prioritization — Not a Final Selection

This is a resource-allocation proposal, not a conclusion that lower-ranked directions are invalid.

| Priority | Direction | Why it is prioritized | Main risk |
|---|---|---|---|
| Tier 1 | D04 Latent mechanism discovery | Directly addresses the restricted candidate hypothesis class; can yield a distinct algorithm | Identifiability and high-dimensional sample complexity |
| Tier 1 | D05 Invariant mechanism learning | Targets the non-IID regime where current TFMs often weaken | Environment labels and confounding |
| Tier 1 | D10 Cluster-aware certification | Repairs a real methodological defect and may yield a theory contribution | Novelty requires a theorem beyond standard cluster splitting |
| Tier 1 | D01 TFM adaptation | Strong practical evidence from recent work; fast to screen | Published DiagScale makes naive reproduction non-novel |
| Tier 2 | D02 Context retrieval | Directly targets the memory/context bottleneck | Prior-art overlap and retrieval failure modes |
| Tier 2 | D07 Mixture of specialists | Plausible complementary model families | Validation overfitting and correlated experts |
| Tier 2 | D06 Shift-aware adaptation | High real-world relevance | Shift assumptions and online feedback |
| Tier 2 | D03 Typed geometry | Clear baseline weakness and tractable implementation | Incremental novelty |
| Tier 3 | D08 Symbolic discovery | Potential scientific interpretability | Crowded field and search cost |
| Tier 3 | D09 Memory compression | Strong efficiency value | May be engineering rather than new science |
| Tier 3 | D11 Reversible continual learning | Clear long-term extension | Scope expansion |
| Tier 3 | D12 Meta-selection | Practical value across regimes | Requires many diverse meta-training tasks |

**Important:** D01 and D02 have the strongest immediate practical evidence in the recent literature, but they are not automatically the strongest novelty candidates. D04, D05 and D10 may have greater scientific contribution potential if their mechanisms and theory survive screening.

---

# 8. Updated Literature and Prior-Art Map

The literature below changes the benchmark and novelty assumptions of the original repository.

| ID | Work | Relevance to ECG |
|---|---|---|
| R01 | TabICLv2, ICML 2026 | Strong open TFM baseline; scalable tabular ICL |
| R02 | TabPFN-3.5 Technical Report, Sep 2026 | New frontier baseline; claims broad benchmark strength and grouped/temporal support |
| R03 | NVIDIA Kumo Tabular, Nov 2026 | New open TFM family with scale/efficiency claims; own report documents grouped/very-large-table limitations |
| R04 | LimiX-2, Sep 2026 | Contextual Mechanism Network; joint context-dependent modeling of p(x,y) rather than only target prediction |
| R05 | Beyond IID: How General Are TFMs, Really?, Jun 2026 | 142-dataset IID/temporal/grouped benchmark; exposes limits of IID-only evaluation |
| R06 | Test-Time Compute for TFMs, Oct 2026 | Direct prior art for DiagScale, adaptation, selective aggregation and attention-guided retrieval |
| R07 | Retrieval & Fine-Tuning for In-Context Tabular Models, NeurIPS 2024 | LoCalPFN: retrieval plus task-specific adaptation |
| R08 | TabArena, NeurIPS 2025 | Living benchmark; highlights validation and ensemble overfitting |
| R09 | SHARP, 2026 preprint | Demonstrates dependence of CV fold statistics and proposes a dependence-aware design |
| R10 | Comprehensive Symbolic Regression Survey, Aug 2026 | More than 300 methods; symbolic search is crowded and requires careful novelty checks |
| R11 | AGOP/RFM and non-neural grokking work, ICML 2025 | Relevant to feature-learning and low-dimensional mechanism discovery |
| R12 | Testing exchangeability by pairwise betting, AISTATS 2024; Sequential Monte Carlo testing by betting, JRSSB 2025 | Existing sequential/exchangeability theory; new certification work must distinguish itself |

## 8.1 Model licensing and use constraints

- **TabPFN-3.5:** code is Apache-2.0, but model weights are under a non-commercial license. Testing, evaluation and internal benchmarking are allowed; commercial/production use and certain use of outputs for training competing models are restricted. Treat it as an evaluation baseline unless the exact intended use is cleared.
- **Kumo Tabular:** weights use OpenMDW-1.1. Preserve the license and notices. The published model report states that grouped and very large contexts remain limitations.
- **LimiX-2:** uses a custom non-commercial license. It permits research/evaluation but contains restrictions on using outputs, representations or derived information to develop or improve competing foundation models. Use only for permitted evaluation unless license counsel/owner confirms the intended use.
- **TabICLv2:** use the official release and pin exact checkpoint/code version.

No model output should be used as a teacher, distillation target or feature source when the applicable license forbids that use.

## 8.2 Prior-art consequences

1. “Use attention to retrieve rows” is not novel by itself.
2. “Fine-tune a few query/key parameters” is not novel by itself.
3. “Use a mixture of tabular models” is not novel by itself.
4. “Use symbolic regression to find equations” is not novel by itself.
5. “Use an e-process on validation loss” is not novel by itself.

The paper contribution must be a new mechanism, theory, evaluation insight or empirical generalization boundary that prior work has not already established.

---

# 9. Experimental Architecture

## 9.1 Waves and gates

### Wave 0 — Integrity and baseline refresh

No new scientific direction should be interpreted until Wave 0 passes.

**G0-A: Reproducibility**
- Freeze the exact branch commit.
- Lock Python, NumPy, SciPy, scikit-learn, PyTorch, CUDA and BLAS versions.
- Record hardware, threads, deterministic flags and model checkpoint hashes.
- Fix `ops/repro_tables.py` comparison keys and version detection.
- Add the missing real `TFMMemory` batched-vs-stock integration test.
- Run all unit, equivalence and invariant tests.

**G0-B: Statistical protocol**
- Define the inferential unit for each dataset.
- Hash exact duplicate rows and group them before splitting.
- Use group-level splits for entity/group data.
- Use forward temporal splits for temporal data.
- Do not treat folds, seeds and regimes as independent datasets.
- Replace small-cell bootstrap claims with dataset-level paired inference.
- Register the primary loss, metric, practical margin and multiplicity correction before results.

**G0-C: Baseline refresh**
- Re-run TabICLv2 at a pinned version.
- Add TabPFN-3.5 where license permits evaluation.
- Add Kumo Tabular.
- Add LimiX-2 only for permitted benchmarking; do not use its outputs as training data.
- Include strong tuned GBDT/MLP baselines such as CatBoost, LightGBM, XGBoost and RealMLP/AutoGluon where feasible.
- Record accuracy, calibration, runtime, memory and license.

**G0-D: Fresh data**
- Keep old development and holdout results sealed as historical evidence.
- Curate a new untouched evaluation pool.
- Prefer BeyondArena/DataFoundry protocols for grouped, temporal, high-cardinality and large-scale tasks.
- Record source, version, license, split and contamination/provenance notes.

## 9.2 Wave 1 — Independent screening

Run D01-S through D12-S independently after G0 passes. The screening budget is deliberately small:

- 3 seeds per task for the first screen.
- 8–12 datasets per direction where appropriate.
- At most three values for one primary hyperparameter.
- One primary metric per job, with secondary metrics reported descriptively.
- A fixed development set and a sealed confirmation set.

Wave 1 is not a leaderboard competition. It is designed to determine whether the central mechanism of each direction is plausible.

## 9.3 Wave 2 — Direction-specific development

A direction proceeds only if its own screening gate passes. A failure in D04 must not block D05 or D10.

For each passing direction:
- add the minimum experiment needed to distinguish competing explanations;
- implement only the mechanism needed for that test;
- compare against the strongest relevant prior-art baseline;
- add ablations that isolate the proposed mechanism;
- update the hypothesis ledger before the next experiment.

Do not start a large hyperparameter sweep to rescue a failed mechanism.

## 9.4 Wave 3 — Independent confirmation

Only the best 2–4 directions proceed to confirmation, chosen by predeclared scientific criteria.

Confirmation requires:
- a fresh dataset/domain pool not used in screening;
- frozen code, model checkpoints and configs;
- at least 5–10 seeds where randomness is material;
- dataset-level paired effect estimates and confidence intervals;
- worst-group/OOD analysis where relevant;
- full runtime and peak memory;
- independent reproduction of the primary result.

## 9.5 Statistical analysis

**Primary inferential unit:** dataset or independent group, depending on the scientific question.

For multiple datasets:
- compute one paired effect summary per dataset;
- use a dataset-level paired permutation/sign-flip test or a hierarchical model;
- report median and mean effect, 95% interval, win/tie/loss counts and practical equivalence region;
- correct for multiple primary comparisons (Holm or a predeclared hierarchical procedure).

For one grouped dataset:
- split and resample at the group level;
- report group-level effects;
- never bootstrap rows as if independent when rows share an entity.

For sequential certification:
- define the null, bounded statistic, filtration and independent unit;
- show \(E[Z_t\mid\mathcal F_{t-1}]\le 0\) under the null;
- prove \(Z_t\ge -1\);
- specify how candidate multiplicity is controlled;
- run at least 2,000 null replications per major design and report Monte Carlo intervals.

Do not interpret a confidence interval over 3 correlated cells as reliable evidence.

---

# 10. Job Registry and Dependency Rules

## 10.1 Job ID convention

- `G0-*`: common integrity and baseline jobs.
- `D01-S` … `D12-S`: independent screening jobs.
- `Dxx-D`: direction-specific development, conditional on its own screen.
- `Dxx-C`: independent confirmation, only for selected directions.

## 10.2 Dependency graph

```text
G0-A (reproducibility) ─┐
G0-B (statistics) ──────┼──> G0 PASS ──> D01-S, D02-S, ... D12-S (parallel)
G0-C (baselines) ───────┤
G0-D (fresh data) ──────┘

D01-S ──> D01-D ──> D01-C (if selected)
D02-S ──> D02-D ──> D02-C (if selected)
D03-S ──> D03-D ──> D03-C (if selected)
...
D12-S ──> D12-D ──> D12-C (if selected)

No Dxx job is a gate for any Dyy job where x != y.
G0-B blocks confirmatory claims if it fails, but does not erase exploratory observations.
```

## 10.3 Execution rule

When one direction's screen passes, start its development job immediately. Do not wait for unrelated directions. When one direction fails, stop only its own descendants and preserve the result. Shared baseline outputs may be cached, but all jobs must record the exact baseline artifact hash.

---

# 11. Direction-Specific Experiment Specifications

## D01-S — TFM adaptation screen

- **Question:** Does a regularized task adapter improve beyond frozen TFM and published DiagScale?
- **Models:** TabICLv2, TabPFN-3.5 (evaluation-only under license), Kumo.
- **Arms:** frozen; published DiagScale; one low-rank adapter; one hierarchical-shrinkage adapter.
- **Data:** 12 tasks across IID/grouped/temporal.
- **Seeds:** 3.
- **Primary metric:** task metric (RMSE or log-loss) chosen before run.
- **Secondary:** calibration, latency, GPU-hours.
- **Output:** `D01-S/metrics.parquet`, adapter checkpoints, config hash, per-task plots.
- **Pass:** new adapter beats DiagScale on the target regime with a dataset-level interval excluding zero, or is within 1% and costs at least 2× less.
- **Fail:** no stable gain, or calibration/latency harm offsets accuracy.

## D02-S — Retrieval screen

- **Question:** Does diversity- and label-aware context selection improve on existing retrieval?
- **Arms:** full context; random matched-size; nearest neighbor; attention retrieval; constrained diversity retrieval.
- **Data:** 12 standard tasks plus rare-class/large-table stress tasks.
- **Seeds:** 3.
- **Primary:** log-loss or RMSE.
- **Diagnostics:** context overlap, class ratio, group coverage, retrieval concentration.
- **Pass:** constrained retrieval beats attention retrieval and matched random in its target regime without rare-class collapse.
- **Fail:** gains disappear under matched controls or retrieval is unstable.

## D03-S — Typed geometry screen

- **Question:** Does typed multi-scale geometry improve a memory learner over isotropic RBF?
- **Arms:** current RBF; one typed mixed kernel; one adaptive multi-scale kernel.
- **Data:** 12 mixed-type tasks, n=500 and n=5,000.
- **Seeds:** 3.
- **Primary:** relative error gap to best baseline.
- **Secondary:** fit time, prediction time, peak RAM.
- **Pass:** at least 25% of the current memory-to-best-model error gap is closed in the target regime with ≤3× runtime.
- **Fail:** only wins after dense tuning or loses on cost.

## D04-S — Multi-index mechanism screen

- **Question:** Can low-dimensional latent mechanisms be recovered when axis-aligned blocks fail?
- **Synthetic tasks:** rotated additive; XOR; multiplicative; sparse 3-way interaction; nuisance dimensions; nonlinear ridge function.
- **Real tasks:** 8 high-dimensional datasets with clean provenance.
- **Arms:** additive EGC; CatBoost; MLP; RFM/AGOP baseline; proposed sparse multi-index learner.
- **Seeds:** 3.
- **Primary:** test risk.
- **Secondary:** principal-angle subspace error on synthetic tasks.
- **Pass:** clear advantage in at least one predeclared high-dimensional regime and nontrivial subspace recovery.
- **Fail:** no advantage over RFM/AGOP or instability across seeds.

## D05-S — Invariant environment screen

- **Question:** Does environment-stable learning improve held-out environment risk?
- **Data:** 8 grouped/temporal datasets with valid environment labels.
- **Arms:** ERM; tuned GBDT; group-DRO; invariant baseline; proposed method.
- **Seeds:** 5.
- **Primary:** worst-environment risk.
- **Secondary:** average risk, calibration and environment-to-environment variance.
- **Pass:** ≥5% worst-environment improvement on multiple independent datasets without a large average-risk penalty.
- **Fail:** improvement depends on one dataset or environment labels leak target information.

## D06-S — Online shift screen

- **Question:** Can online adaptation improve prequential risk under controlled drift?
- **Streams:** covariate shift; label shift; concept drift; abrupt and gradual drift.
- **Arms:** static; periodic retraining; online update; shift-aware update + calibration.
- **Seeds:** 3 stream seeds.
- **Primary:** cumulative prequential loss.
- **Secondary:** detection delay, false alarms, coverage and rollback count.
- **Pass:** ≥5% cumulative-loss reduction in a defined shift regime while meeting registered coverage/false-alarm criteria.
- **Fail:** adaptation overreacts or cannot distinguish shift types.

## D07-S — Specialist router screen

- **Question:** Does an OOF-trained router beat the strongest fixed expert?
- **Experts:** TFM, CatBoost/LightGBM, RealMLP and one local/structural learner.
- **Arms:** best fixed expert; uniform average; greedy ensemble; dataset-level router; query-level router.
- **Data:** 12 development datasets, leave-one-dataset-out.
- **Seeds:** 3.
- **Primary:** dataset-level paired loss.
- **Secondary:** worst-group loss, router entropy, inference cost.
- **Pass:** improvement over the best fixed expert on fresh datasets without a severe worst-group regression.
- **Fail:** router gains vanish under strict nested validation.

## D08-S — Symbolic discovery screen

- **Question:** Does a constrained program search recover true equations better than current symbolic baselines?
- **Data:** 10 synthetic equation tasks + 4 real scientific/engineering datasets.
- **Arms:** PySR/strong symbolic baseline; sparse regression; AI Feynman where applicable; proposed constrained search.
- **Seeds:** 3.
- **Primary:** equation recovery/structural equivalence on synthetic data.
- **Secondary:** test risk, complexity, stability and dimensional consistency.
- **Pass:** improves recovery or stability, not only prediction.
- **Fail:** complex expressions fit noise or fail across seeds.

## D09-S — Context compression screen

- **Question:** How much context can be removed without materially degrading prediction?
- **Data:** 8 large tasks.
- **Budgets:** 10%, 25%, 50% of full context.
- **Arms:** random; k-center; leverage/coreset; diversity-aware support set.
- **Seeds:** 3.
- **Primary:** relative error to full-context model.
- **Secondary:** latency, memory, calibration and rare-class recall.
- **Pass:** retain ≥99% of full-context performance at 25–30% context cost on multiple tasks.
- **Fail:** rare groups or tails are lost.

## D10-S — Cluster-aware validity screen

- **Question:** Which validation/certification design controls false consolidation under dependence?
- **Null designs:** IID; exact duplicates; grouped clusters; repeated entities; temporal blocks.
- **Arms:** row split; group split; group-level e-process; appropriate dependence-aware resampling/evaluation.
- **Replications:** ≥2,000 per major null design.
- **Primary:** false-consolidation rate and Monte Carlo interval.
- **Secondary:** power and average stopping time under alternatives.
- **Pass:** registered type-I control under every design for which a guarantee is claimed.
- **Fail:** any claim exceeds the actual assumptions.

## D11-S — Reversible continual-learning screen

- **Question:** Can reversible updates reduce forgetting under drift?
- **Streams:** class-incremental; covariate drift; concept drift.
- **Arms:** static; full retrain; online update; replay; reversible update.
- **Seeds:** 3.
- **Primary:** cumulative prequential loss.
- **Secondary:** forgetting, adaptation delay, rollback frequency and memory growth.
- **Pass:** improvement in at least two stream regimes with controlled false rollback.
- **Fail:** update/rollback instability.

## D12-S — Meta-selection screen

- **Question:** Can task metadata predict a good model family on unseen datasets?
- **Data:** development tasks with training-side descriptors and OOF predictions.
- **Validation:** leave-one-dataset-out and leave-one-domain-out.
- **Arms:** best global model; simple descriptor rules; meta-router.
- **Seeds:** 3.
- **Primary:** compute-adjusted regret versus the best available model per task.
- **Secondary:** accuracy and selection calibration.
- **Pass:** lower regret on unseen datasets without identity leakage.
- **Fail:** gains disappear under domain-held-out evaluation.

---

# 12. Confirmation Criteria and Kill Rules

## 12.1 Common confirmation criteria

A direction can be promoted to a paper candidate only if:

1. Its primary hypothesis was registered before confirmation.
2. The implementation passes correctness and reproducibility tests.
3. The method beats the strongest relevant baseline on a fresh evaluation pool, or demonstrates a clearly valuable non-inferiority/cost trade-off.
4. The effect is not driven by one dataset or one seed.
5. The confidence interval is based on the correct inferential unit.
6. The method has a clear failure boundary.
7. Prior-art review identifies a genuine contribution.
8. The complete result can be independently reproduced.

## 12.2 Practical effect thresholds

For ordinary prediction directions, the default confirmation target is:

- at least 3% relative reduction in the primary loss on the predeclared target regime, with a dataset-level interval excluding zero; **or**
- non-inferiority within 1% while reducing measured end-to-end cost by at least 2×.

These are screening defaults, not universal laws. If the application has a different meaningful margin, register that margin before running the confirmation job.

For OOD directions, report average and worst-environment effects. A method must not trade a small average gain for a large worst-group failure.

For statistical-method directions, the primary target is validity under the stated assumptions, with power reported separately. A high power result does not compensate for an invalid type-I error rate.

## 12.3 Kill rules

Stop a direction when:
- the central hypothesis is contradicted by a correctly implemented, adequately powered test;
- its apparent gain disappears against the nearest prior-art baseline;
- it requires test-set tuning to work;
- its performance gain is smaller than the practical margin and no efficiency/robustness value remains;
- its compute or memory cost is outside the registered budget;
- its result cannot be reproduced.

Do not stop a direction because an unrelated direction failed.

---

# 13. Mathematical and Theoretical Work Required

The theoretical agenda should follow the direction that survives experiments.

- **D01:** stability and generalization of low-dimensional adaptation under small task samples; effect of regularization and initialization.
- **D02:** retrieval selection bias, context coverage, query-batch dependence and rare-class preservation.
- **D03:** conditions under which a typed multi-kernel estimator improves risk; approximation and sample-complexity bounds.
- **D04:** identifiability of \(B\), recovery error under sparse/rotated mechanisms, and sample complexity as a function of intrinsic rank.
- **D05:** assumptions under which environment invariance improves held-out environment risk; counterexamples under hidden confounding.
- **D06:** validity of weighted risk and calibration under estimated density ratios; drift detection guarantees.
- **D07:** risk of an OOF-trained router; conditions for safe fallback and non-inferiority.
- **D08:** complexity-penalized equation selection, multiple search correction and recovery guarantees.
- **D09:** predictive distortion bounds under context compression.
- **D10:** group-level e-process theorem under independent clusters; explicit limitations for dependent time series.
- **D11:** regret/forgetting bounds for reversible updates under drift assumptions.
- **D12:** meta-generalization across tasks and uncertainty in algorithm selection.

Every theorem must include:
- exact statement;
- assumptions;
- proof or complete proof sketch;
- counterexamples or failure conditions;
- connection to measurable experimental outcomes.

Do not manufacture a theorem to make a method appear novel. If only a conjecture is available, label it as such.

---

# 14. Recommended First Execution Order

This order is an execution convenience, not a dependency among scientific directions.

1. **G0-A and G0-B:** repair reproducibility and statistical inference first.
2. **G0-C and G0-D:** refresh baselines and construct a fresh evaluation pool in parallel.
3. **D10-S:** run the validity screen alongside baseline refresh; it is needed to interpret later claims.
4. **D04-S and D05-S:** prioritize structural discovery and non-IID generalization as higher-novelty candidates.
5. **D01-S and D02-S:** run practical TFM adaptation and retrieval screens in parallel.
6. **D03-S and D07-S:** evaluate geometry and expert routing.
7. **D06-S, D08-S, D09-S, D11-S and D12-S:** run only after their data and dependencies are ready; these remain independent.

Do not wait for all twelve screens before starting the development job of a direction that has passed its own gate.

---

# 15. Coding Agent Handoff Contract

The Coding Agent must:

1. Read this PDF and all supporting files.
2. Verify repository branch and commit before touching code.
3. Read `CLAUDE.md`, `docs/HANDOFF.md`, `state/STATE.md` and `state/DECISIONS.md`.
4. Keep the existing stopped orchestration loop stopped unless the owner explicitly authorizes a restart.
5. Never use a historical holdout as a fresh confirmation set.
6. Implement one direction in an isolated module/branch/worktree.
7. Add unit tests and an end-to-end test for the actual model integration.
8. Lock protocol, configs, dataset manifests and code hash before execution.
9. Store every result with job ID, hypothesis ID, direction ID, commit, environment, checkpoint hash, dataset hash, split hash and seed.
10. Preserve all negative results.
11. Update the hypothesis ledger and decision log after each gate.
12. Start only the next job belonging to a direction whose own gate passed.
13. Never claim a model guarantee for a metric or predictor not covered by the proof.
14. Never use model outputs for distillation or training where the license prohibits it.
15. Do not modify both research branches, open PRs, delete data or change orchestration without owner approval.

---

# 16. Required Deliverables and Repository Layout

Create a new research package in a separate worktree or review folder. Do not overwrite the historical V2.0 files.

```text
research_v1/
  README_AGENT.md
  RESEARCH_MASTER_PLAN.md
  RESEARCH_DIRECTIONS.md
  ROOT_CAUSE_AUDIT.md
  PRIOR_ART.md
  HYPOTHESES.md
  EXPERIMENT_REGISTRY.json
  EXECUTION_PLAN.yaml
  EXPERIMENT_DEPENDENCY_GRAPH.json
  MANIFEST.json
  results/
    positive/
    negative/
    inconclusive/
  logs/
  configs/
  papers/
```

The PDF and Markdown must agree. The JSON/YAML registry must use the same direction IDs and job IDs as the plan.

---

# 17. Final Recommendation

Do not continue EGC v2.0 as if the only missing component were a better kernel. Keep its certification engine and historical results as reusable research assets, but separate the future research portfolio into independent mechanisms.

The most promising scientific opportunity is not “EGC beats every tabular model.” It is to discover **when and why a model family fails, identify the latent or invariant mechanism responsible, and build a method whose improvement survives realistic non-IID evaluation and correct statistical testing**.

The first decision should be made by the Wave-1 evidence, not by loyalty to an existing architecture.

**End state:** one or more independently validated methods with clear applicability boundaries, or a rigorous negative result that explains why the proposed mechanism does not generalize. Both are scientifically preferable to an unsupported SOTA claim.

---

# References

[R01] Qu et al. (2026). *TabICLv2: A Better, Faster, Scalable, and Open Tabular Foundation Model.* ICML 2026. https://proceedings.mlr.press/v306/qu26a.html

[R02] Jäger et al. (2026). *TabPFN-3.5: Technical Report.* arXiv:2609.17895. https://arxiv.org/abs/2609.17895

[R03] Qu et al. (2026). *NVIDIA Kumo Tabular: Pushing the Accuracy–Efficiency Frontier for Tabular Prediction.* arXiv:2611.23001. https://arxiv.org/abs/2611.23001

[R04] Zhang et al. (2026). *LimiX-2: A Contextual Mechanism Network Towards General Structured-Data Intelligence.* arXiv:2609.17488. https://arxiv.org/abs/2609.17488

[R05] Purucker et al. (2026). *Beyond IID: How General Are Tabular Foundation Models, Really?* arXiv:2606.30410. https://arxiv.org/abs/2606.30410

[R06] Ning, Biloš, Wilson, Zhang, Rasul, Song, Schneider & Nevmyvaka (2026). *Test-Time Compute for Tabular Foundation Models: Mechanisms, Gains, and Limits.* arXiv:2610.12005. https://arxiv.org/abs/2610.12005

[R07] Thomas et al. (2024). *Retrieval & Fine-Tuning for In-Context Tabular Models.* NeurIPS 2024. https://proceedings.neurips.cc/paper_files/paper/2024/hash/c40daf14d7a6469e65116507c21faeb7-Abstract-Conference.html

[R08] Erickson et al. (2025). *TabArena: A Living Benchmark for Machine Learning on Tabular Data.* NeurIPS 2025. https://proceedings.neurips.cc/paper_files/paper/2025/hash/1697e3fb412da11dc9488249f9e7bbc9-Abstract-Datasets_and_Benchmarks_Track.html

[R09] Zeng et al. (2026). *Widespread use of invalid statistical tests in biomedical machine learning.* bioRxiv preprint; introduces SHARP (Split-HAlf RePeated). https://doi.org/10.64898/2026.05.17.724301

[R10] Palakonda et al. (2026). *A Comprehensive Survey on Symbolic Regression.* https://doi.org/10.1007/s11831-026-10681-w

[R11] Mallinar et al. (2025). *Emergence in non-neural models: grokking modular arithmetic via average gradient outer product.* ICML 2025. https://proceedings.mlr.press/v267/mallinar25a.html

[R12] Saha & Ramdas (2024). *Testing exchangeability by pairwise betting.* AISTATS 2024. https://proceedings.mlr.press/v238/saha24b.html

[R13] Ramdas et al. (2022). *Testing exchangeability: Fork-convexity, supermartingales and e-processes.* https://doi.org/10.1016/j.ijar.2021.06.017

[R14] Jäger et al. (2026). TabPFN-3.5 model license. https://huggingface.co/Prior-Labs/tabpfn_3_5/blob/main/LICENSE

[R15] NVIDIA. Kumo Tabular model license. https://huggingface.co/nvidia/Kumo-Tabular/blob/main/LICENSE

[R16] StableAI. LimiX-2 Non-Commercial License. https://huggingface.co/stable-ai/LimiX-2/blob/main/LICENSE

---

# Appendix A — Interpretation Rules

- **Supported:** registered criterion met with valid protocol.
- **Not supported:** evidence does not meet the registered criterion.
- **Refuted:** a registered prediction is contradicted by a valid, adequately powered experiment.
- **Inconclusive:** data or power are insufficient to decide.
- **Implementation failure:** the experiment did not test the hypothesis because the code/protocol failed.
- **Exploratory:** post-hoc observation; useful for designing a new preregistered test, not confirmatory evidence.

# Appendix B — Minimum Result Schema

Each result row should include:

`job_id`, `direction_id`, `hypothesis_id`, `status`, `commit_sha`, `code_sha`, `environment_lock_hash`, `model_name`, `model_checkpoint_hash`, `license_id`, `dataset_id`, `dataset_hash`, `split_hash`, `grouping_rule`, `seed`, `primary_metric`, `primary_value`, `baseline_value`, `effect`, `ci_low`, `ci_high`, `runtime_fit_s`, `runtime_predict_s`, `peak_ram_mb`, `peak_vram_mb`, `protocol_hash`, `artifact_uri`, `notes`.

# Appendix C — Non-Negotiable Interpretation

A model that is not statistically worse than its own weak baseline is not necessarily competitive. A model that improves average IID risk is not necessarily robust. A zero-step result is not proof that no residual signal exists. A significant result from an invalid inferential unit is not evidence. A paper direction is not selected until it survives a fresh confirmation protocol.

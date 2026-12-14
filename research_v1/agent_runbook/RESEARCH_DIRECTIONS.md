
# ECG — Independent Research Directions

This file is a concise index of the twelve independent directions in the full Master Plan. Each direction has its own screen, gate and continuation path.

| ID | Direction | Main mechanism | Main target regime | Independence |
|---|---|---|---|---|
| D01 | Model-native TFM adaptation | Parameter-efficient query/key or attention adaptation | IID and shift-specific tasks | Independent of EGC |
| D02 | Query-conditioned context retrieval | Relevance + diversity + label/group coverage | Large contexts, rare classes | Independent of D01 |
| D03 | Typed multi-scale memory geometry | Mixed-type kernels and task-adaptive metric | Mixed features, missingness, local structure | Independent memory learner |
| D04 | Latent low-dimensional mechanism discovery | Sparse multi-index / projection pursuit | High-dimensional, rotated interactions | Independent structural learner |
| D05 | Cross-environment invariant learning | Stable mechanism / group-risk optimization | Grouped and temporal OOD | Independent of memory/TFM adaptation |
| D06 | Shift-aware online adaptation | Drift detection, weighted risk, calibration | Streaming and non-stationary data | Independent of D05 |
| D07 | Uncertainty-driven specialist router | OOF-trained mixture of TFM, GBDT, local and structural experts | Heterogeneous task regimes | Independent ensemble system |
| D08 | Symbolic/programmatic discovery | Equation/program search with complexity control | Scientific/engineering data | Independent symbolic learner |
| D09 | Predictive memory compression | Coreset/support-set compression | Large context and efficiency | Independent compression method |
| D10 | Cluster-aware anytime certification | Group-level evidence process and valid inference | Duplicates, groups, repeated entities | Independent statistical-method track |
| D11 | Reversible continual learning | Versioned updates, drift evidence and rollback | Continual/streaming tasks | Independent continual learner |
| D12 | Meta-learned algorithm selection | Task descriptors and OOF behavior predict algorithm choice | Cross-dataset generalization | Independent meta-learning system |

## D01 — Model-native TFM adaptation
Test frozen models against published DiagScale and a genuinely distinct regularized adapter. DiagScale itself is prior art; reproducing it is a baseline, not a contribution.

## D02 — Context retrieval
Test full context, matched random, nearest-neighbor, attention retrieval and diversity/label-aware retrieval. Explicitly monitor rare-class collapse and repeated-row concentration.

## D03 — Typed geometry
Test current RBF against a typed mixed kernel and an adaptive multi-scale kernel. Keep model-specific preprocessing and raw schema metadata.

## D04 — Latent mechanism discovery
Test rotated additive, XOR, multiplicative, sparse high-order and nuisance-dimension generators. Recover the latent subspace where ground truth is known.

## D05 — Invariant mechanism learning
Use true environment/group labels and hold out entire environments. Report worst-environment risk, not only average IID score.

## D06 — Shift-aware online adaptation
Separate covariate shift, label shift and concept drift. Evaluate prequential loss, coverage, detection delay and false alarms.

## D07 — Specialist router
Train only on out-of-fold predictions. Compare best fixed expert, averaging, greedy selection, dataset-level routing and query-level routing.

## D08 — Symbolic discovery
Compare with strong symbolic regression baselines. Measure equation recovery and stability, not only prediction accuracy.

## D09 — Memory compression
Compare random, k-center, leverage/coreset and diversity-aware support sets at 10%, 25% and 50% context budgets.

## D10 — Cluster-aware certification
Define the independent unit correctly. For independent groups, certify group-level bounded loss. For temporal dependence, prove a new result before making a guarantee.

## D11 — Reversible continual learning
Compare static, retraining, online update, replay and reversible update under class-incremental, covariate and concept drift.

## D12 — Meta-learned algorithm selection
Use training-side descriptors and OOF behavior. Evaluate leave-one-dataset-out and leave-one-domain-out to prevent dataset identity leakage.

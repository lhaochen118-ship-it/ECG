
# ECG — Hypothesis Ledger V1.0

All entries below are **proposed hypotheses**, not validated findings. Each direction is independent.

| Hypothesis ID | Direction | Hypothesis | Primary falsifier |
|---|---|---|---|
| H-D01 | D01 | A regularized task adapter improves beyond frozen TFM and published DiagScale in at least one predeclared regime | No improvement over DiagScale or cost/quality trade-off fails |
| H-D02 | D02 | Diversity/label/group-constrained retrieval beats attention-only and matched-random context | No gain under matched controls or rare-class collapse |
| H-D03 | D03 | Typed multi-scale geometry closes at least 25% of the current memory-to-best-model gap | No stable gain or runtime >3x |
| H-D04 | D04 | A low-dimensional latent mechanism learner recovers rotated/high-order structure missed by axis-aligned blocks | No subspace recovery or no predictive gain over strong baselines |
| H-D05 | D05 | Environment-stable learning improves worst-environment risk | No gain under held-out environment evaluation |
| H-D06 | D06 | Shift-aware online adaptation reduces cumulative prequential loss while preserving registered coverage/false-alarm control | Adaptation harms risk or violates coverage |
| H-D07 | D07 | An OOF-trained specialist router beats the best fixed expert on unseen tasks | Gain vanishes under nested/leave-domain-out evaluation |
| H-D08 | D08 | Complexity-controlled symbolic search improves equation recovery/stability | No improvement over strong symbolic baselines |
| H-D09 | D09 | A compressed support set preserves at least 99% of full-context performance at 25–30% context cost | Compression degrades rare groups or performance beyond margin |
| H-D10 | D10 | Group-level certification controls type-I error under independent-cluster sampling | False-consolidation rate exceeds registered bound |
| H-D11 | D11 | Reversible updates reduce forgetting and cumulative stream risk | No improvement over replay/retraining or false rollback |
| H-D12 | D12 | A meta-router lowers compute-adjusted regret on unseen datasets | Dataset identity leakage or no leave-domain-out gain |

## Common evidence labels

- SUPPORTED: registered criterion met with valid protocol.
- NOT_SUPPORTED: evidence does not meet criterion.
- REFUTED: valid, adequately powered test contradicts registered prediction.
- INCONCLUSIVE: insufficient power/data.
- IMPLEMENTATION_FAILURE: code/protocol did not test the hypothesis.
- EXPLORATORY: post-hoc observation only.

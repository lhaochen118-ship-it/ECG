
# ECG — Prior-Art and Baseline Refresh

Research date: 12 December 2026.

| ID | Work | Venue/status | Relevance | Required treatment |
|---|---|---|---|---|
| R01 | TabICLv2 | ICML 2026 | Open, scalable TFM baseline | Pin official version/checkpoint |
| R02 | TabPFN-3.5 | Technical report, Sep 2026 | Current frontier; broad benchmark claims | Evaluation only unless license allows more |
| R03 | NVIDIA Kumo Tabular | Technical report, Nov 2026 | Open TFM; efficiency and scale | Include; respect OpenMDW-1.1 |
| R04 | LimiX-2 | arXiv, Sep 2026 | Contextual Mechanism Network, joint p(x,y) modeling | Benchmark only; strict non-commercial restrictions |
| R05 | Beyond IID / BeyondArena | 2026 | 142 curated IID, temporal and grouped tasks | Adopt task regimes/protocols |
| R06 | Test-Time Compute for TFMs | arXiv, Oct 2026 | DiagScale, aggregation, attention retrieval | Direct prior art for D01/D02 |
| R07 | LoCalPFN | NeurIPS 2024 | Retrieval + fine-tuning | Baseline for D02 |
| R08 | TabArena | NeurIPS 2025 | Living benchmark and validation overfit | Use robust benchmark practice |
| R09 | SHARP | 2026 preprint | CV fold dependence | Consider for model comparison inference |
| R10 | Symbolic Regression Survey | 2026 | 300+ methods | Strong novelty audit for D08 |
| R11 | AGOP/RFM work | ICML 2025 | Feature learning and low-dimensional structure | Baseline/prior art for D04 |
| R12 | Pairwise betting / sequential MC tests | AISTATS 2024 / JRSSB 2025 | Exchangeability and e-processes | Prior art for D10 |

## Key findings from the literature

1. TabPFN-3.5's authors report state-of-the-art rankings across seven benchmarks and support for grouped/temporal, high-cardinality and multimodal table settings. These are author-reported results and must be independently reproduced.
2. Kumo Tabular reports strong performance and open weights, but its own report identifies weaker generalization to unseen groups and very large contexts.
3. LimiX-2 changes the ICL organizing principle toward context-dependent joint modeling of p(x,y|D), a relevant conceptual alternative to target-only prediction.
4. BeyondArena evaluates 142 curated datasets and reports that current TFMs are strongest on tiny-to-medium IID tasks while tree-based and deep learners remain strong on non-IID, large and high-dimensional tasks.
5. DiagScale reports gains with a very small trainable parameter fraction across TabPFN-3, TabICLv2 and TabFM. Therefore, generic query-key scaling adaptation is prior art.
6. Attention-guided retrieval has mixed effects on standard tasks and can fail badly when it distorts class composition or concentrates on repeated rows.
7. TabArena highlights validation and ensemble overfitting; the new plan must keep model selection separate from final confirmation.

## Licensing notes

- TabPFN-3.5 code is Apache-2.0, but weights are non-commercial. Evaluation is permitted; outputs and derivative use have restrictions.
- Kumo weights are OpenMDW-1.1. Keep the license and notices.
- LimiX-2 has a custom non-commercial license with restrictions on using outputs/representations/information to improve competing foundation models. Do not use it as a teacher or distillation source without explicit clearance.

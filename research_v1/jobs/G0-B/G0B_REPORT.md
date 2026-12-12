# G0-B — statistical validity: report

Protocol: `protocol.md` (locked in commit 09aaedc before the full run). Code: `sim.py`, `analyse.py`.
Raw: `raw/null_s0of1.jsonl` (22,000 units), `raw/power_s0of1.jsonl` (3,000). Tables: `null_calibration.csv`,
`power.csv`, `verdict.json`. Object: the shipped EGC v2.0 pipeline (defaults, baseline mode, α = 0.05).

## Verdict: **PASS** (validity for every claimed design)

False-consolidation rate (consolidated AND true gain on fresh independent units ≤ 0), 2,000 reps each,
95 % Wilson interval:

| Design | row_eproc (current) | group_eproc | row_boot | group_boot | time_block |
|---|---|---|---|---|---|
| B01 IID | **0.000** [0, .002] ✓claimed | **0.000** [0, .002] ✓claimed | .009 | .0085 | – |
| B02 exact duplicates | **.541 [.519, .562]** (not claimed) | **0.000** [0, .002] ✓claimed | .843 | .755 | – |
| B03 near duplicates | .001 | **0.000** ✓claimed | .004 | .002 | – |
| B04 random intercept | .0005 | **0.000** ✓claimed | .0175 | .015 | – |
| B05 repeated entities | 0.000 | **0.000** ✓claimed | .015 | .010 | 0.000 |
| B06 AR(1) | 0.000 | 0.000 (no claim) | .011 | .010 | .012 |
| B07 adaptive K=1/10/50/100 | **.0005/0/0/0** ✓claimed | – | .005–.013 | .0045–.013 | – |
| B08 rare class + group imbalance | 0.000 | **0.000** ✓claimed | .0235 | .023 | – |

## Findings
1. **RC-04 confirmed and quantified.** With exact duplicates split at row level (B02), the current protocol
   consolidates a checkpoint that does *not* improve on new sources in 54 % of replications (Wilson
   51.9–56.2 %; any-consolidation 60 %). Row and cluster bootstraps on the same row split are worse (84 %, 76 %):
   the leak is in the split, not only in the inference. A source-disjoint split + per-source e-process has
   0/2,000 false consolidations while consolidating in 93 % of replications — all of them real improvements over
   the (leak-free, therefore weaker) memory reference.
2. **Adaptive search length** (B07, path length 1–100 blocks) does not inflate the row e-process (≤ 1/2,000):
   proposals are chosen on S only and checkpoints are Bonferroni-corrected.
3. **Bootstraps are anti-conservative relative to the e-processes** (1–2.4 % vs ≤ 0.05 %), still below α in the
   non-duplicate designs; they are not claimed.
4. The e-processes are very conservative (rates far below α) — see the power caveat.

## Power — INCONCLUSIVE (design limitation, reported as run)
Alternatives y = δ·x₁ + noise (δ = 0.1/0.2/0.5, B01 and B04, 500 reps): consolidations with positive true gain
were 0–1.6 % for the e-processes and ≤ 31 % for bootstraps (`power.csv`). The registered alternative is absorbed by
the memory-only reference (an RBF kernel smoother captures a linear effect in d = 5), so there is little or no
improvement *over the reference* to detect; this measures the alternative design, not the e-process.
Consequence: power must be characterised in D10 with alternatives whose true gain over the reference is measured
and non-zero (e.g. structure the isotropic memory misses). No change to the null verdict.

## Scope / not covered
- Temporal dependence (B06): no guarantee claimed for any method; results descriptive.
- The group-level guarantee is for the cluster-weighted estimand (each independent unit weighted equally).
- Seeds used here are not reused for any method development.

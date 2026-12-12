# G0-B protocol — statistical validity (LOCKED before the full run)

Runbook §2 G0-B. Code: `sim.py` (this commit). Seeds: smoke 5,000,000+; null 1,000,000·design_idx + rep
(B07: 70,000,000 + 10,000·K + rep); power 900,000,000+. Calibration seeds are never used for anything else.

## Object under test
The *shipped* EGC v2.0 regression / binary pipeline (`ecl.egc.EGC`, `ecl.egc_clf.EGCClassifier`, defaults,
mode = baseline: every geometric checkpoint vs the memory-only reference, Bonferroni α/|checkpoints|, α = 0.05).
Only the S/V split and the aggregation of z are changed by hooks; the proposal, memory, statistic z and e-process are
the repository code.

## Null designs (one data set per replication, 2,000 replications each)
| ID | n | Generator | Independent unit |
|---|---|---|---|
| B01 | 600 | IID x ~ N(0, I5), y ~ N(0,1) independent | row |
| B02 | 600 | 300 sources × 2 exact duplicate rows | source |
| B03 | 600 | 150 sources × 4 near-duplicates (x + 0.05ε, y + 0.1ε) | source |
| B04 | 600 | 30 groups × 20; x = c_g + 0.5ε (features identify group); y = b_g + e, ICC 0.3 | group |
| B05 | 600 | 60 entities × 10 periods; x = c_i + 0.1t + 0.3ε; y = 0.6 b_i + 0.8 e | entity |
| B06 | 600 | AR(1) x (ρ 0.9), AR(1) y (ρ 0.6), independent | block of 20 steps (no guarantee claimed) |
| B07 | 600 | B01 data; adaptive search length max_steps K ∈ {1, 10, 50, 100} | row |
| B08 | 800 | binary; 1 group of 400 + 20 groups of 20; group-specific rare rate (base 5 %, logit sd 0.8); x identifies group | group |

## Methods compared (same data per replication)
- `row_eproc` — current protocol: random row split + row-level e-process.
- `row_boot` — same fit / z-vectors; 1,000-draw row bootstrap one-sided lower bound at α/|cps|.
- `group_boot` — same fit / z-vectors; cluster bootstrap over V units.
- `group_eproc` — unit-disjoint S/V split (≈40 % rows in V) + e-process on per-unit mean z (still ≥ −1),
  units in a fixed random order.
- `time_block` (B05, B06) — forward split (first 60 % in time → S), row e-process. Descriptive only.

## Outcome (primary) — defined before the full run
A replication counts as a **false consolidation** for a method if the method consolidates a checkpoint (the one with
the lowest V loss among those its rule accepts) AND that checkpoint's true improvement over the memory-only reference,
in the certified loss (Huber / clipped log-loss; RC-08), measured on ≥ 4,000 fresh rows from **new independent units**
(new rows / sources / groups / entities; B06: the next 400 steps of the same series), is ≤ 0.
Rate = (#false consolidations) / 2,000. Any-consolidation rate is reported descriptively.

Change log (before any full-run row existed): the first smoke draft counted every consolidation as false. Smoke
showed group-split consolidations with true gain +0.18…+0.42: under a unit-disjoint split the memory-only reference
is poor for new units, so a block that corrects it is a *real* improvement. EGC's null is "no improvement over the
reference on new units", so the primary outcome was redefined as above.

## Validity claims and pass rule
- `row_eproc` claims validity for IID rows only → assessed on B01 and B07.
- `group_eproc` claims validity for independent units → assessed on B01–B05, B08. No claim for B06.
- Bootstraps claim nothing a priori (they are approximations); their calibration is reported.
- A claimed design PASSES if the 95 % Wilson interval of the false-consolidation rate contains a value ≤ 0.05
  (i.e. lower bound ≤ 0.05). A point estimate alone is never used.
- G0-B PASS = every claimed (method, design) passes. Failures of unclaimed designs are reported, not hidden.

## Power (after null calibration; separate seeds)
B01 (row_eproc, bootstraps, group_eproc with unit = row) and B04 (group_eproc, bootstraps) with a transferable signal
y = δ·x₁(std) + √(1−δ²)·noise, δ ∈ {0.1, 0.2, 0.5}, 500 replications each. Report P(consolidate with true gain > 0)
and the e-process stopping index `n_used`.

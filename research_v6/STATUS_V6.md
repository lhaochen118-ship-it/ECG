# STATUS V6.0 SABER — verdict of all 56 registered tests (2026-12-15, level full)

Total: **44 PASS · 6 REPORTED · 1 PARTIAL_PASS (C0-06) · 1 FAIL (S1-19) · 4 NOT_RUN (W4)**.
Gates: W0 PASS · W1 PASS · **W2 FAIL** (mass_coverage_all, multiplicity artefact; D-029) · **W3 FAIL** (0/8 positive tasks) · W4 NOT_RUN.

Details: `FINAL_REPORT_V6.md`. Reports: `results/<job>/REPORT.md`. Raw data: `results/<job>/raw/full/`.

## W0-AUDIT (gate PASS)
| ID | Name | Verdict |
|---|---|---|
| C0-01 | Repository/protected-path guard | PASS |
| C0-02 | Protocol/code/data hash lock | PASS |
| C0-03 | Split isolation | PASS (130 checks) |
| C0-04 | Seed determinism | PASS (100) |
| C0-05 | Data-use/license audit | PASS (mercedes_benz, allstate_claims are NOT untouched) |
| C0-06 | Prior-art kill audit | PARTIAL_PASS (T8/T9 dropped) |

## W1-CORRECTNESS (gate PASS) — all 20 PASS
| ID | Name | Result |
|---|---|---|
| A0-01 | Frozen base immutability | PASS 0/100 |
| A0-02 | S-only residual path | PASS 0/100 |
| A0-03 | V-label mutation invariance | PASS 0/200 |
| A0-04 | Target-label isolation | PASS 0/100 |
| A0-05 | Huber displacement bound | PASS 0/1e6 |
| A0-06 | Grüss penalty inequality | PASS 0/1e6 |
| A0-07 | Exact-bin limit | PASS 0/1e4 |
| A0-08 | Betting Z lower bound | PASS 0/1e6 |
| A0-09 | E-process null calibration | PASS .0196/.0174/.0162 |
| A0-10 | Theta monotonicity | PASS 0/1e5 |
| A0-11 | Lower-CS inversion | PASS 0/1000 |
| A0-12 | Simultaneous bin/scale coverage | PASS miss 2/5000 |
| A0-13 | Target CP interval edges | PASS 0/1e5 |
| A0-14 | Target-mass coverage | PASS miss 100/5000 (screening FAIL, n=500) |
| A0-15 | Simplex confidence-set feasibility | PASS 0/1e5 |
| A0-16 | LP vs brute force | PASS 0/1e4 |
| A0-17 | Local-scale post-selection | PASS 0/1000 |
| A0-18 | Support-gate fallback | PASS 0/1e4 |
| A0-19 | Certificate/deployment identity | PASS 0/1e5 |
| A0-20 | Alpha/delta accounting | PASS 0/58 |

## W2-SYNTH (gate FAIL)
| ID | Name | Verdict |
|---|---|---|
| S1-01 | Exact-ratio global null | PASS |
| S1-02 | Heterogeneous-bin null | PASS |
| S1-03 | High constant density ratio | PASS |
| S1-04 | Within-bin ratio variation within L_w | PASS (validity), SABER power 0; WLTT-grid invalid |
| S1-05 | Ratio oscillation beyond L_w | REPORTED (SABER 0 FC; WLTT-grid 37%) |
| S1-06 | Concept-shift negative control | REPORTED (drift .8: 100% FC for all methods) |
| S1-07 | Source support hole | PASS |
| S1-08 | Rare target-mass bin | PASS (screening FAIL) |
| S1-09 | One high-gain bin | PASS |
| S1-10 | Mixed positive/negative bins | PASS |
| S1-11 | Low variance, small gain | REPORTED (SABER > V5 > EB) |
| S1-12 | High variance | PASS |
| S1-13 | Local scale grid selection | PASS |
| S1-14 | SABER vs pointwise envelope | PASS |
| S1-15 | Target-mass uncertainty | PASS |
| S1-16 | Adaptive vs uniform allocation | PASS (no gain from adaptive) |
| S1-17 | Optional stopping | PASS |
| S1-18 | Bin count J = 2..16 | PASS |
| S1-19 | No-residual negative control | **FAIL** (2/2000 cert with G≡.001; rate ≤ α) |
| S1-20 | Multiplicity / adversarial scale selection | PASS |

## W3-DEV (gate FAIL)
| ID | Name | Verdict |
|---|---|---|
| R3-01 | Replay E3 temporal support mismatch | PASS (0 harm, 0 certificates) |
| R3-02 | Replay E3b same-window design | REPORTED (NO_UPDATE 20/20) |
| R3-03 | Six non-temporal tasks | REPORTED (NO_UPDATE 60/60) |
| R3-04 | Fair retraining baselines | PASS |
| R3-05 | L_w sensitivity curve | REPORTED (certifies only at L_w=0) |
| R3-06 | Partition/support leakage audit | PASS |

## W4-CONFIRM — NOT_RUN (blocked by the W2 and W3 gates)
| ID | Name | Verdict |
|---|---|---|
| C4-01 | Fresh tabular confirmation | NOT_RUN |
| C4-02 | Fresh temporal/domain confirmation | NOT_RUN |
| C4-03 | Final safety audit | NOT_RUN |
| C4-04 | Final practical utility gate | NOT_RUN |
The untouched tasks (superconductivity, physiochemical_protein, grid_stability, cpu_activity) stay unused and are kept for the next batch.

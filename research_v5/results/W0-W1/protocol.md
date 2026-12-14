# V5.1 W0 + W1 protocol — C0-01..04, E0-01..14, P0-01..05, S0-01..07

Registered 2026-12-14 before any V5 run. Code under test: `research_v5/common`, `track_e`, `track_p`, `track_s`,
`experiments` at the commit that adds this file. Suites: `research_v5/tests/test_{c0,e0,p0,s0}.py`
plus the spec reference `research_v5/spec/test_ratio_set_reference.py`.

* Level: the registry "full" counts (env `V5_LEVEL=full`), after a smoke pass (`V5_LEVEL=smoke`).
* PASS for a test ID = its pytest test(s) pass at the full level. Any failure stops the owning track (C0 stops all).
* Tolerances are fixed in the test code (exact `array_equal` for identity/equality contracts; 1e-9 for
  e-process direct-product equivalence; CP-upper <= .06 for E0-11 any-step error over 5,000 paths;
  CP-lower >= 1 - delta - .01 for S0-02 coverage over 5,000 reps per J).
* Analysis: `analysis.py` parses the JUnit XML into `summary.json` / `verdict.json` (per test ID).

Registered deviations / clarifications
1. E0-06: the Huber delta is an S-wide statistic (`HuberLoss.from_targets(y_S)`), so poisoning y[I_k] changes it
   for every fold. The sentinel therefore holds delta fixed and replays the S-selected (spec, eta) sequence; it then
   checks that fold k's block predictions and held-out state are bit-identical. The delta dependence is documented,
   not hidden: it is an S-only quantity and does not touch V.
2. E0-13 uses bases that are defined for NaN/inf/extreme inputs (an oracle with imputation), since the test targets
   the residual learner; non-finite y fails closed with status `fail_closed:nonfinite_y`.
3. P0-05 checks the fast prefix-state allocator against a step-by-step `MixtureBettingEProcess` implementation
   and a no-peek poisoning test over >= 100k allocation decisions.

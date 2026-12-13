# A5b-TIGHT-BOUND — dev report (13-12)

**Verdict: FAIL (validity).** Protocol `protocol.md` (locked a6027d2), tables `A5b_TABLES.md`, raw `raw/dev.jsonl`
(160 rows, 0 failures, ~3 min CPU locally).

- Change vs A5: loss bound L from the anchor's S-only losses (binary: max; regression: 0.99 quantile), both losses
  clipped at L.
- Result: false FEATURE_SIGNAL in the xnull scenario 40/80 (aGRAPA; corporate 20/20, nba 20/20), 20/80 (grid) —
  A5 had 0/80. Clipping at the anchor's own maximum caps the candidate's large losses but not the anchor's, so the
  clipped-loss contrast favours any candidate: the tested estimand is no longer the true loss difference.
- Power did not improve where it mattered: corporate promotes 11/20 (as A5, median relative gain 61% on the clipped
  scale); nba SR 0/20.
- Conclusion: a tighter bound is only valid if it bounds the true loss difference (e.g. predictions clipped into a
  predeclared range so the loss range really shrinks); clipping losses below their range is not. A6 stays not run.

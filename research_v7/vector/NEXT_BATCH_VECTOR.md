# VECTOR — next batch ideas (run together next time; none chosen on test data)
1. Population terms from an empirical-Bernstein / variance-adaptive bound on b and Q (t_b ~ sd(d) instead of range) —
   the range-based terms are what kill real-data power (W3 diagnosis). Expected to keep validity (T5 with EB).
2. Batch-mode primary with a separate, small population-shift test (two-stage: certify on V in batch, check M vs V covariate
   shift with a CS); the W3b batch arms deployed safely on bike (20/20, 0 harmful).
3. Declared/estimated sigma: replace worst-case sigma = .5 by a certified variance upper bound from S (VECTOR noise term
   scales linearly with sigma; declared-sigma batch doubled the bike gain .0033 -> .0059).
4. phi from F-quantile bins (piecewise-constant shift) instead of [1, d]: smaller R‖Ma‖ on real tasks.
5. ray2 / union geometry as real-data primary when the effective rank is 1 (bike has 1 dominant candidate).
6. M2 power (V2-06 .708 at n_V=500): select geometry with a data-split selector, or colopt (T8) as primary for r > 1.
7. W4: obtain >= 12 fresh task families (owner), or redefine W4 on time-split holdouts of the 2 untouched families + new
   OpenML regression tasks with a frozen manifest.
8. Ops: estimate unit cost from n (diamonds cost 6 was the slowest unit); shard W3 full on Kaggle only if > 20 min locally.
9. Measure sd(d_k) and sd(d_k d_l) on M for bike/wind first: this decides whether an EB population bound can ever beat the
   plug-in gain (DIAG: even a 10x shrink leaves .033 > .009 on bike).
10. Direction-wise betting CS for b (reuse V6/V7 betting with clipped directions, the confirmed V7 X6 ingredient) instead of
    the Gaussian noise ball; keep the structural R/eps terms.
11. Benchmarks with genuine structural shift (WILDS regression / multi-domain time series) where pooling should pay.

## Status after W5 (2026-12-17)
- Done:
  - 1 (EB population): valid, but still blocks at m ≈ 1300;
  - 4 (bins φ): best batch arm, about 2× the [1, d] φ;
  - 5 (union): no gain;
  - 9 (sd measured: .009–.044).
- New ideas (W6 candidates):
  - 12. **Decouple U from the benchmark split.** Population certificates with a large unlabeled target pool. Needs a
    protocol where U ≥ 10⁵ covariates come from the target regime. Bike has no such pool, so a synthetic or semi-synthetic
    design with large U, or a dataset with abundant unlabeled target covariates, is required.
  - 13. **Bins-φ batch as the real-data primary** + richer maps (bins × candidate interactions; J chosen on S by OOF).
    Validate on the known-law semi-synthetic family first (validity of the structural model is only declared on real data).
  - 14. **Betting-based population term:** replace Bernstein with a betting CS on g_k and h_kl. Tighter for heavy-tailed d
    (M_k = 4–9× sd).
  - 15. **W2 M2 power:** scalar_V5 has power 1.0 at n_V = 500 on M2 but no target validity under shift. Investigate a
    hybrid with an explicit shift test (scalar on V certifies the source gain; a covariate-shift CS bounds the transfer).
16. Optional: re-run W2 full with the final optimizer on Kaggle (14 shards, ~1 h) for a complete decision-equality check (smoke: 0/157 200 changed).

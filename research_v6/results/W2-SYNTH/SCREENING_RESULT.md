# W2-SYNTH screening (500 reps/design) — result and decision

- 17/20 tests PASS, 3 REPORTED (S1-05, S1-06, S1-11). **S1-08 FAIL**, so the **W2 gate FAILs at screening** on only one criterion:
  `mass_coverage_all`. The q-coverage of rare_m2000 is .970 (15/500 misses, CP upper .047 > .035); S1-14 hinoiseB_n500 is .954.
- All validity criteria PASS at screening: false certificates 0 in every null; simultaneous CS coverage ≥ .998; anytime FC .008/.002.
- Diagnosis (after the fact, run separately and NOT used to change any rule): a direct 20,000-rep simulation of the CP mass set gives miss rate
  .0208 (Q_INC), .0203 (S1-08 q), .0238 (uniform). All are < δ = .025. At 500 reps, the registered rule "CP upper ≤ δ+.01" can only pass if the
  observed miss rate is ≤ ~.019, so it is underpowered at the screening size. The same thing happened to A0-14 at screening, and A0-14 PASSed at full.
- **Decision:** this is not a validity red flag → run full as registered (2000–5000 reps/design). The full rule decides S1-08 and the gate.
  This decision and the post-hoc diagnosis are recorded here before the full results are opened.

Notable screening observations (to be confirmed at full):
- S1-04 tilt alternatives: SABER power **0** at L_w ∈ {.25,.5,1}. The κ penalty (∝ B) erases the gain. WLTT certifies 100%.
- **WLTT-grid is invalid under within-bin tilt:** in tiltnull_Lw1.0 it certifies 99.8% of nulls, Lw0.5 37%, Lw0.25 7.4%, and S1-05 36–42%.
  SABER: 0.
- S1-06 concept drift .8: SABER (and every method) certifies 100% with a TRUE target loss. This is outside the theorem, as declared.
- S1-14: S_pointwise power ≈ 0 everywhere; SABER 1.0 (A, n≥2000) and .39/.98 (B, n=2000/5000). The S1-14 criterion PASSes.

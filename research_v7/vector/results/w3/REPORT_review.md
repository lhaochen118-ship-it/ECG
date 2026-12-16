# W3 review (after screening, before lock)
- Screening (3 seeds, local 117 s): frozen analysis FAIL only on R3-03 (VECTOR primary gains on >= 3/8 tasks):
  primary deploys 0 times on every real task, all R in {.5,1,2,4} x eps in {0,.02,.05}. R3-01/02/04/05/08 True.
- Diagnosis: (1) population terms 2 t_b ||a||_1 + t_Q ||a||_1^2 use the global range of the [0,1]-clipped loss, which on
  m ~ 1e3-1e4 targets exceeds the attainable gains (~.01 on bike); (2) sigma = .5 (worst case for [0,1] outcomes) makes the
  coord noise term large; (3) unclipped candidate differences inflate ranges. Batch mode (no population term) deploys on bike.
- Not a code bug: semi-synthetic `none` power 1.0, `select` .82, harmful 0; X3 CMM replay matches (R3-08).
- Classification at screening: MILD_NEG for real-data power (not FAIL: 0 harmful, valid, power on semi-synthetic).
- Action (D-033): register W3b variants (protocol addendum), lock, run full; the primary and the gate are unchanged.

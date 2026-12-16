# W2 review (between screening and full; written before the lock)

Smoke (100 reps, local) and screening (500 reps, 10 Kaggle CPU shards) of the frozen analysis:
- smoke: G1 "failed" only through 2/100 events (N1 n=2000; M4_samesign vec_sel noncover). Inspection: every null false
  certification has LCB ~1e-6 with a ~ 0.01 (tiny-step ray optimum after a noise excursion past the bound) — the
  legitimate alpha-level failure mode, total 5/2000 = .25% over all null cells; with 100 reps a CP upper <= .06 is not
  attainable with 2 events. No code defect found.
- screening: **GATE_W2 PASS** (G1, G2, G3, G4 PASS, 0 red flags), 20/21 registry conditions; V2-06 (M2) power
  .766 < .8 at n_V = 500 (M2 still counts in G3/G4: 0.77 vs SABER 0.10, no valid comparator above .10).
  Out-of-scope S3: harmful certification ~100% (expected: T10 impossibility), S2: 0 harmful.
- Kaggle timing: 534 units, 10 shards, ~745 s compute per shard (Kaggle CPU ~4x slower per core than this
  container); queue/boot dominated the wall time.
Decision: no code change; lock W1 (with w2_synth as an imported module) and W2, run W1 full locally, W2 full as 14
shards (10 Kaggle + 4 local).

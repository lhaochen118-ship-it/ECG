# D04-D report — sample efficiency and identifiability of low-dimensional mechanism discovery
Protocol locked 5390af7; Kaggle e09 `ecg-d04d` (one kernel, CPU, 1 thread per worker, 1,096 s); 900/900 rows, 0
implementation failures. Tables: `D04D_TABLES.md`; verdict: `verdict.json`.

1. **Question.** Is M1's small-n failure in D04-S an optimisation failure or a statistical one, and does M1 recover B
   where the classical estimators fail?
2. **Verdict: PASS.** (a) M1/M1-ms reaches capture ≥ 0.9 no later than the best subspace baseline on 4/4
   generators. (b) On G01 and G05 at n ≥ 4,096, **M1-ms** has the lowest risk with a paired 95 % t lower bound > 0
   vs the best comparator (G01 vs RFM: +0.12 / +0.038 MSE; G05 vs LightGBM: +0.051 / +0.046). Single-start M1 does
   **not** meet (b) on G05 (LightGBM is better: 0.176 vs 0.596 at 4,096).
3. **Q1: mostly optimisation.** Restarts change G05 n90 from 8,192 to 4,096, capture at 2,048 from 0.34 to 0.79, and
   G06 capture at 512 from 0.24 to 0.75. Single-start seed sd is large (G05 4,096: 0.30; G07 4,096: 0.52). The
   restart protocol is part of the method from now on; M1 single start is not reliable.
4. **Statistical limit remains.** No method recovers B at n ≤ 1,024 on G05, or at n ≤ 2,048 on G07 (d = 500). The
   oracle-B head reaches the risk floor at n = 512, so the remaining gap is subspace estimation.
5. **Q2 (G06, radial).** As expected, SIR has no signal (capture ≈ 0.015 at every n). SAVE recovers slowly
   (n90 = 4,096). M1 and MLP-OPG both reach n90 = 1,024 (a tie, so no advantage for M1 there).
6. **Baselines.** RFM (B3) is the strongest subspace competitor at d ≤ 200 (n90 4,096 on G01, 8,192 on G05) but
   collapses at d = 500 (capture 0.10 at 8,192). MLP-OPG improves with n but stays behind except on G06.
7. **Risk.** At n = 8,192, M1/M1-ms are within 3–12 % of the oracle-B floor on all generators.
8. **Limits.** Synthetic single-index/multi-index generators with the true rank given to the subspace baselines. M1
   chooses its rank by inner validation, which helps the baselines. Real-task value was absent in D04-S.
9. **Platform.** All arms ran in one kernel on the same CPU configuration.
10. **No novelty/SOTA claim.** This is gradient-based linear-subspace learning (relatives: MAVE, OPG, RFM, deep
    index models).
11. **Decision.** D04 is a candidate for Wave 3 confirmation, with M1-ms (5 restarts) as the registered method and
    claims restricted to n ≥ 4,096, d ≤ 200 synthetic mechanisms plus a fresh real-task check. Real-task gains are
    not expected (D04-S).
12. **Artifacts.** `raw/{smoke,full}.jsonl`, `raw/pip_freeze.txt`, `analyse_d04d.py`.

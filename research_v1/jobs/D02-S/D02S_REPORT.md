# D02-S report — query-conditioned context retrieval for a TFM (screen)
Protocol locked 99e1708; Kaggle e08 `ecg-d02-screen` (one RTX PRO 6000 kernel, TabPFN-3.5 defaults, 1,317 s);
792/792 rows, 0 implementation failures. Tables: `D02_TABLES.md`; verdict: `verdict.json`.

1. **Question.** Does relevance + diversity (M1) or relevance + diversity + coverage (M2) retrieval of a budgeted
   context beat matched random and nearest-neighbour contexts?
2. **Verdict: FAIL.** At the predeclared budget of 512, neither M1 (−2.0 % vs B1, CI [−9.1, +5.0]) nor M2 (−18.8 %,
   [−59.4, +21.8]) beats matched random. M1 also drops rare classes (context class ratio 0.00 on bank 1 % and
   creditcard). The verdict would have been capped at INCONCLUSIVE in any case, because B3 (attention retrieval)
   was NOT_RUN.
3. **What retrieval does do.** M1 beats plain kNN retrieval (B2) at 128 (+8.0 % [+2.8, +13.1]) and 512 (+5.0 %
   [+0.8, +9.1]): diversity repairs part of kNN's damage. kNN itself is worse than random (−7.8 % at 512).
4. **Ablation attribution.** M1-randRel (random relevance, diversity kept) is at least as good as M1 vs B1 (+2.2 %
   [−1.7, +6.1]). The relevance signal adds nothing over diversity on these tasks.
5. **Coverage (M2).** Class quotas fix rare-class collapse (ratio ≥ 0.98 on every T02 case) but hurt loss: on
   creditcard the logloss is 2–5× B1's at budgets 128/512. Forcing prevalence-matched positives into tiny local
   contexts miscalibrates. M2-qIndep (one shared context) is the worst arm everywhere.
6. **Shift (T05).** On electricity (forward temporal), random budgeted contexts beat the full pool (0.62–0.65 vs
   0.705). This looks like recency/dilution, not retrieval, and is worth noting for D11/D06-type directions.
7. **Grouped tasks.** On moneyball and pbcseq the pool (≤ 1,000 rows) is smaller than the 2,048 budget, so all arms
   are identical there. At 128/512 no arm beats B1 by more than noise.
8. **Full pool.** B0 is best on every IID/rare case. Budgeted retrieval does not substitute for full context with
   TabPFN-3.5 at ≤ 10k rows.
9. **Platform.** All arms ran in one kernel, same GPU, same TFM settings.
10. **Limits.** 12 cases, 3 reps, one TFM, and B3 not available. This is a negative screen, not a proof that
    retrieval cannot help at pool sizes beyond the TFM's context limit.
11. **Decision.** Do not advance D02 to D02-D. If revisited, the only open question is retrieval for pools far
    above the TFM context limit, where B0 is infeasible.
12. **Artifacts.** `raw/{smoke,full}_w*.jsonl`, `raw/pip_freeze.txt`, `analyse_d02.py`.

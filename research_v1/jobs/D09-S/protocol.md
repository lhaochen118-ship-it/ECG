# D09-S protocol — predictive context compression for a TFM (LOCKED before the full run)

Runbook §12. Code: `sim_d09.py` (same commit; reuses data preparation, TFM wrapper and loss from the locked D02-S
code). One Kaggle RTX kernel; TFM = TabPFN-3.5 (evaluation use only), defaults, identical for all arms.

## Tasks (screen partition, registered splits reps 0–2; available context = training pool capped at 10,000;
≤ 2,000 test rows, seeded)
| type | tasks |
|---|---|
| balanced IID | bank_customer_churn, diamonds |
| rare class / high cardinality | kick, click_prediction |
| grouped / entity | pbcseq, moneyball |
| temporal | electricity_nsw, online_news |

## Arms (budgets 10 %, 25 %, 50 % of the available context; B0 = full context)
- **B0** full context. **B1** random subset (3 fixed draws, mean). **B2** k-center (greedy farthest-first on
  standardised features, seeded start). **B3** leverage-score sampling (ridge leverage of the standardised feature
  matrix, λ = 1e-3·trace/d; sampling without replacement ∝ leverage, seeded).
- **M1** diversity + coverage: (i) group floor: one row from each training group (random within group) while that
  uses ≤ 50 % of the budget; (ii) class quotas max(5, round(k·π_c)) with the largest class absorbing the excess;
  (iii) the remaining slots by farthest-first traversal subject to the quotas.
- Ablations: **M1-noDiv** (coverage, then random fill); coverage removed = B2 (k-center); random with identical budget = B1.

## Metrics
Primary: relative degradation from full context = loss / loss(B0) − 1 (logloss; RMSE for diamonds, moneyball,
online_news). Secondary: minority-class recall at threshold = pool prevalence (binary), ECE, worst-group loss over
test groups with ≥ 10 rows (grouped tasks), selection time, TFM fit+predict time, context size.

## Gate (budget 25 %)
- **PASS:** M1 mean relative degradation ≤ 1 % (mean of 3 reps) on at least 2 datasets, with minority recall not
  more than 5 points below B0 on the rare-class tasks and worst-group loss not more than 5 % above B0 on the grouped
  tasks, and selection + inference time below B0's inference time.
- **FAIL:** rare classes / groups are dropped (above limits) or selection overhead erases the savings.
- Otherwise **INCONCLUSIVE**. Attribution: if B1 (random) also meets the ≤ 1 % criterion on the same datasets, the
  report states that compression works without selection, and M1 gets no credit for it.

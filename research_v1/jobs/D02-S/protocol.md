# D02-S protocol — query-conditioned context retrieval (LOCKED before the full run)

Runbook §5. Code: `sim_d02.py` (same commit). Runs entirely on one Kaggle RTX PRO 6000 kernel.
TFM: TabPFN-3.5 (pinned checkpoint, evaluation use only), default settings, the same for all arms.

## Tasks (screen partition, registered splits reps 0–2; train pool capped at 10,000; ≤ 2,000 test queries, seeded)
| case | data | isolates |
|---|---|---|
| T01 | bank_customer_churn, diamonds (IID) | basic retrieval value |
| T02 | bank_customer_churn with the pool's positive rate subsampled to 1 %, 5 %, 20 % (test queries subsampled to the same rate; smoke showed an unchanged test set turns the case into a prior-shift test); sick_thyroid, creditcard_fraud, kick (natural rare classes) | rare-class collapse |
| T03 | moneyball (teams, sizes 1…40+), pbcseq (patients) | group imbalance / coverage |
| T04 | bank_customer_churn with 10 % of the pool (the rows nearest a seeded anchor) replicated 4× exactly and 4× with N(0, 0.01·sd) jitter on numeric columns | duplicate domination |
| T05 | pbcseq (group-held-out), electricity_nsw (forward temporal) | retrieval under shift |
| T06 | every case at context budgets 128, 512, 2,048 | budget trade-off |

## Arms (budget k ∈ {128, 512, 2048}; distances on train-fitted standardised features `NumericPrep`)
Queries are grouped into 16 k-means clusters (fitted on the queries' features, seeded); each cluster receives one context.
- **B0** full pool (≤ 10,000 rows; not budget-matched; reference).
- **B1** matched-size random context (3 fixed draws; mean loss reported).
- **B2** nearest-neighbour retrieval: the k pool rows with the smallest distance to the cluster's queries
  (score = min distance to any query of the cluster).
- **B3** attention-guided retrieval: **NOT_RUN** — the pinned TabPFN-3.5 / TabICL APIs do not expose attention weights
  without modifying model internals, and no published implementation is available offline. Consequence: the
  runbook PASS condition (beat attention retrieval) cannot be met; the screen is at best INCONCLUSIVE.
- **M1** relevance + diversity: greedy MMR, score = −relevance-distance − 0.5 · max-similarity to the selected set
  (similarity = exp(−distance²/median²)), over the 5k most relevant candidates.
- **M2** M1 + coverage: class quotas ≥ max(5, round(k·π_c)) using pool proportions (classification) and at most
  25 % of the context from any single group (grouped tasks); quotas filled by MMR order.
- Ablations: **M2-noDiv** (coverage + relevance only), **M1-randRel** (random relevance score, diversity kept),
  **M2-qIndep** (query-independent: one MMR + coverage context on the pool centroid for all queries).

## Metrics
Primary: task loss (logloss; RMSE for diamonds/moneyball). Diagnostics per context: minority-class fraction,
largest-group share, duplicate rate (exact duplicate rows), mean pairwise similarity, retrieval time.

## Gate (regime predeclared: budget 512, all cases)
- Dataset-level effect = mean over reps of relative loss reduction vs the comparator, per dataset/case (12 units: bank, diamonds, bank 1 %, 5 %, 20 %, sick_thyroid, creditcard_fraud, kick, moneyball, pbcseq, bank-dup, electricity_nsw).
- **PASS** would require M1 or M2 to beat B1 **and** B3 with a 95 % t-interval over datasets excluding 0 and no
  rare-class collapse (context minority fraction ≥ 50 % of the pool's on every T02 case). With B3 unavailable the
  verdict is capped at **INCONCLUSIVE**; the comparisons vs B1 and B2 are reported with the same interval rule.
- **FAIL:** gain vs matched random disappears (interval includes 0 or favours B1) or contexts systematically drop rare
  classes / groups.

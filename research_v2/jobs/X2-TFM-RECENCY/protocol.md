# X2-TFM-RECENCY — protocol (locked before the run; side track from research_v1 §6.4 / §7.3)

Origin: on electricity_nsw every reduced TabPFN context beat the full pool in D02 and D09 (−7…−11%); hypothesis
recency/dilution under temporal shift (not accepted from those results; needs its own protocol).
Hypothesis: under forward-chaining temporal evaluation, giving TabPFN-3.5 only the most recent k training rows (R1)
beats the full 10k pool (B0) and a random k-subset (B1).

Tasks (screen partition temporal, registered forward-chaining splits reps 0–2: train = first 60/70/80% capped to the
most recent 10,000 rows, test = next 10%, <= 2,000 test rows seeded): electricity_nsw (logloss), online_news (MAE),
bike_sharing_dc (RMSE), wind_ireland (RMSE). Confirm-partition temporal tasks (beijing_pm25, electricity_prices_icon,
kickstarter_projects) are NOT touched here.
Arms (k in {1000, 2500, 5000}, capped at pool size): B0 full pool; B1 random k (3 draws, mean); R1 most recent k;
R2 recency-weighted sampling without replacement, weight exp(−age/k), age = recency rank (3 draws, mean).
TFM: TabPFN-3.5 defaults (research_v1 models.make), identical for all arms; one Kaggle RTX PRO 6000 kernel, offline
assets as in D09-S. Query batch: batch-size fallback (all 2,000 test rows at once, ladder 1024 … 32 on OOM;
recorded per row).
Primary comparison: R1 at k = 2,500 vs B0 and vs B1(k = 2,500), 3-rep mean loss per task.
Gate: PASS if R1(2500) < B0 in >= 3/4 tasks AND R1(2500) < B1(2500) in >= 3/4 tasks AND mean relative improvement
vs B0 >= 2%. FAIL if R1(2500) < B0 in <= 2/4 tasks. Otherwise INCONCLUSIVE. Other k and R2 descriptive.
If PASS: a confirmation protocol on the confirm-partition temporal tasks (5 reps where available) is locked first.
Seeds: test subsample 81,000,000 + 1000 task + rep; selection 82,000,000 + 1000 draw + 10 rep + k.

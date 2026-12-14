# D4-ARD-FRESH-DEV — protocol (S1, locked before run)
Question: does the frozen M2_800_50 (D2 choice; code, preprocessing NumericPrep, LOO-λ grid, GP seed rule unchanged)
beat B0 on regression tasks never used to develop ARD/M2?
Tasks (chosen from metadata only, before any label was used; repo-wide usage audit R0-REPO-AUDIT: only G0-D
fetch/profile touched them): house_prices_ames (1,460 rows, d_prep 307), employee_salaries (9,228; high-card cats),
qsar_tid_11 (5,742; 1,024 numeric). Reserved for D6 and not loaded here: mercedes_benz, allstate_claims.
Metric: manifest primary metric (RMSE for all three). Splits: 5 fresh seeds (75,000,000+1000·task+rep): random 20%
test (evaluation capped at 2,000 rows), train subsample n ∈ {500, 2000, 5000} capped at the available train rows
(ames {500, 1168}; employee {500, 2000, 5000}; qsar {500, 2000, 4594}) → 8 task-size cells × 5 reps = 40 units.
Arms: B0, M1 (sklearn GP-ARD, 400 rows), M2_800_50, LGB. M1 per-fit wall cap 300 s (it took > 11 min on ames n=500,
d=307, measured before lock): a timed-out M1 is recorded as TIMEOUT with time = 300 s, excluded from accuracy
comparisons, and counted as dominated on time by M2.
Gate: (1) M2 < B0 (cell mean) in ≥ 70% of cells (≥ 6/8); (2) paired bootstrap 95% CI of mean log(loss M2/B0) over 40
units has upper < 0; (3) no task with median per-unit ratio M2/B0 > 1.05; (4) pooled time M2/B0 ≤ 1.5;
(5) Pareto: vs M1 — pooled time M2 ≤ .67·M1 (timeouts at 300 s) OR mean log(M2/M1) ≤ log 1.02 with CI upper
≤ log 1.05 on units where M1 finished; vs LGB — mean log(M2/LGB) < 0 (LGB is faster, so M2 must be more accurate).
PASS: all. FAIL: (1) or (2) fails, or any task degrades > 5%. INCONCLUSIVE: only (4)/(5) fail.
Platform: Kaggle CPU, 2 kernels (internet on; data from OpenML with manifest content-hash check). Cap 3 h.

# X1b-D03R-CHEAP — protocol (dev follow-up of X1; locked before the dev run)

Owner request 13-12. X1 failed only on runtime (M2 3.26x B0 > 3x). Change vs X1: M2 GP subsample 800 rows (was 1,500)
and 50 Adam steps (was 100), fixed before running. New subsample seeds 72,000,000+ (GP subsample 99,000,000+rep and
torch seed 0 as X1). Same 4 screen-partition regression tasks, n {500, 5000}, 3 reps, arms B0, M1, M2, LGB; 4 workers,
1 thread each. Gate = X1 gate (analyse_x1b.py): PASS if M2 < B0 in >= 6/8 cells, mean gap closed >= 25%, total M2
runtime <= 3x B0, peak <= 2 GB; FAIL if M2 < B0 in <= 5/8 or runtime/memory exceeded; else INCONCLUSIVE.
S0 smoke moneyball n=500 rep 0: OK. Confirm-partition data stays untouched (confirmation only after PASS, own protocol).

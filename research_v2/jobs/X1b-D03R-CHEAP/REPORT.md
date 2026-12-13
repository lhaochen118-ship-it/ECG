# X1b-D03R-CHEAP — dev report (13-12)

**Verdict: PASS.** Protocol `protocol.md` (locked a6027d2), tables `X1b_TABLES.md`, raw `raw/dev.jsonl` (24 units,
0 failures, ~5 min on 4 CPU workers locally).

- Change vs X1: M2 fits the ARD GP length scales on 800 rows with 50 Adam steps (X1: 1,500 rows, 100 steps).
- M2 < B0 in 8/8 cells; mean RMSE change vs B0 −13.1% (bike −22/−18%, diamonds −17/−14%, moneyball −16/−12%,
  wind −6.1/−0.3%). Vs LightGBM: better in 6/8 cells (bike worse +4%/+14%). Mean gap closed 395% (cells with B0 > LGB).
- Runtime M2/B0 1.10x (limit 3x; X1 was 3.26x); peak 1.08 GB.
- Descriptive: M1 (sklearn GP, 400 rows) is better than M2 on bike and equal on moneyball; M2 < M1 in 3/8 cells.
- Next per protocol: confirmation on the untouched confirm-partition regression tasks with its own locked protocol.

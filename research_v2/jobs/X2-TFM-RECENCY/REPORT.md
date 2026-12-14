# X2-TFM-RECENCY — REPORT

**Verdict: FAIL** (locked gate in `protocol.md`; analysis `analyse_x2.py`, tables `X2_TABLES.md`).

## Hypothesis
For a TabPFN-3.5 memory on temporal tasks, filling the context with the most recent k rows (R1) beats the full-pool
default (B0) and a random k-row context (B1). R2 = recency-weighted sampling (descriptive).

## Protocol
DEV tasks electricity_nsw, online_news, bike_sharing_dc, wind_ireland; k ∈ {1000, 2500, 5000}; 3 reps; seeds
81,000,000 + 1000·task + rep (test subsample), 82,000,000 + … (selection). Primary contrast R1(k=2500).
Gate: PASS if R1 < B0 on ≥ 3/4 tasks AND R1 < B1 on ≥ 3/4 AND mean relative gain vs B0 ≥ 2%; FAIL if R1 < B0 on ≤ 2/4.

## Result (k = 2500, mean loss over 3 reps)
| task | B0 | B1 | R1 | R1 vs B0 |
|---|---|---|---|---|
| electricity_nsw | 0.685 | 0.635 | 0.713 | worse (+4.1%) |
| online_news | 2794 | 2843 | 2862 | worse (+2.4%) |
| bike_sharing_dc | 130.3 | 128.9 | 81.8 | better (−37%) |
| wind_ireland | 2.978 | 3.019 | 2.824 | better (−5.2%) |

R1 < B0 on 2/4 and R1 < B1 on 2/4 → FAIL, although the mean relative gain (+9.0%) is driven by bike_sharing_dc.
Recency helps strongly where the target drifts with calendar time (bike demand) and hurts on electricity_nsw, where
random context (B1) is best at every k. R2 (descriptive, not gated) at k = 2500 is below B0 on 3/4 tasks (electricity −5.7%, bike −1.5%, wind −2.1%;
online_news +1.5%) but loses the large bike_sharing gain of R1; it is not a tested claim. Negative result kept.

## Raw / compute
`raw/dev.jsonl` (120 rows, 0 failures), `raw/smoke.jsonl` (2 rows). Kaggle RTX PRO 6000, alias e11, kernel
ecg-v2-x2-recency (queued > 95 min, ran < 5 min). Unit wall total 143 s (inference 70 s). Query batch from the
OOM-fallback ladder (`research_v2/lib/bsfallback.py`): first rung (whole query set, 657–2000 rows) succeeded in all
120 units — no OOM, no fallback needed.

## Next
No confirmation run (gate FAIL). A task-adaptive variant (choose recency vs random on an S-only temporal split) would
be a new protocol and needs owner approval.

# Wave 1 summary (screens; no confirmation claims)
Updated 2026-12-12 ~22:45 UTC. Each line links to the 12-point report in `jobs/<ID>/`.

| ID | verdict | one-line reason |
|---|---|---|
| D02-S | FAIL | Query-conditioned retrieval does not beat matched random at budget 512; relevance adds nothing over diversity; class quotas hurt calibration (B3 attention retrieval NOT_RUN). |
| D03-S | pending | Local run in progress. |
| D04-S | PASS | Learned low-dim subspace beats RFM/LightGBM on G01/G05 at n = 4,096; no real-task gain. |
| D04-D | PASS | With 5 restarts (M1-ms), n90 ≤ best subspace baseline on 4/4 generators and lowest risk on G01/G05 at n ≥ 4,096; small-n failure was mostly optimisation. |
| D05-S | FAIL | No dataset meets the rule; slope-stability test misses spurious features. |
| D06-S | INCONCLUSIVE | Only concept shift shows a gain (+3.5 %, below the 5 % rule); type tests cannot separate X vs Y shift. |
| D09-S | FAIL | 25 % compression keeps loss within 1 % on 3 tasks but drops minority recall by 20 pts (kick); greedy selection overhead > inference saved. |
| D10-S | PASS | Unit-level e-process: 0/2000 false consolidations on every claimed design (row-level up to 54 %); low power; EGC Huber δ = 0 bug on extreme imbalance. |
| D11-S | INCONCLUSIVE | Only T04 meets the rule; rollback never mattered, gain came from detector flush. |
| D01-S, D07-S | not started | Need TFM internals (D01) / OOF expert store incl. GPU experts (D07). |
| D08-S | blocked | PySR needs Julia, not available offline. |
| D12-S | deferred | 23 eligible tasks < 30 → exploratory only. |

Cross-screen observation (not a claim): on electricity_nsw (forward temporal shift) every reduced TFM context beat
the full context in both D02 and D09 → candidate for a separately registered recency-selection protocol.

Wave 3 candidates (2–4, fresh holdout only): **D04** (M1-ms, synthetic mechanisms n ≥ 4,096, d ≤ 200, + fresh real
check), **D10** (after EGC Huber δ floor; power improvement as D10-D). Decision pending D03-S and owner review.

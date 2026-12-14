# Wave 1 summary (screens; no confirmation claims)
Updated 2026-12-12 ~23:30 UTC. Each line links to the 12-point report in `jobs/<ID>/`.

| ID | verdict | one-line reason |
|---|---|---|
| D02-S | FAIL | Query-conditioned retrieval does not beat matched random at budget 512; relevance adds nothing over diversity; class quotas hurt calibration (B3 attention retrieval NOT_RUN). |
| D03-S | FAIL | ARD memory beats isotropic RBF in 5/8 real cells (rule 6); on regression it closes the whole memory gap and beats LightGBM, loses on binary kick and diamonds n=500; GP length-scale fit fails at d ≥ 50 noise dims. |
| D04-S | PASS | Learned low-dim subspace beats RFM/LightGBM on G01/G05 at n = 4,096; no real-task gain. |
| D04-D | PASS | With 5 restarts (M1-ms), n90 ≤ best subspace baseline on 4/4 generators and lowest risk on G01/G05 at n ≥ 4,096; small-n failure was mostly optimisation. |
| D05-S | FAIL | No dataset meets the rule; slope-stability test misses spurious features. |
| D06-S | INCONCLUSIVE | Only concept shift shows a gain (+3.5 %, below the 5 % rule); type tests cannot separate X vs Y shift. |
| D09-S | FAIL | 25 % compression keeps loss within 1 % on 3 tasks but drops minority recall by 20 pts (kick); greedy selection overhead > inference saved. |
| D10-S | PASS | Unit-level e-process: 0/2000 false consolidations on every claimed design (row-level up to 54 %); low power; N05_1to50 5.7 % failures = test-harness unit-split bug (empty S), fixed 2026-12-13. |
| D11-S | INCONCLUSIVE | Only T04 meets the rule; rollback never mattered, gain came from detector flush. |
| D01-S, D07-S | not started | Need TFM internals (D01) / OOF expert store incl. GPU experts (D07). |
| D08-S | blocked | PySR needs Julia, not available offline. |
| D12-S | deferred | 23 eligible tasks < 30 → exploratory only. |

Cross-screen observation (not a claim): on electricity_nsw (forward temporal shift) every reduced TFM context beat
the full context in both D02 and D09 → candidate for a separately registered recency-selection protocol.

Wave 3 candidates (2–4, fresh holdout only): **D04** (M1-ms, synthetic mechanisms n ≥ 4,096, d ≤ 200, + fresh real
check), **D10** (harness split fixed; power improvement as D10-D). D03 regression-only ARD geometry is a possible new registered direction (not a Wave 3 candidate under its own gate). Owner review requested.

## Wave 3 (13-12, owner chose D04 + D10; protocols locked 00a08e8)
| ID | verdict | note |
|---|---|---|
| D04-C | CONFIRMED (synthetic, 6/8 cells) | fails H03 n=4,096 (capture 0.66, uniform inputs) and H04 n=4,096 (single index ≈ MLP-OPG/SIR); real part descriptive: worst arm on 3 real tasks, diverges on mip |
| D10-C | CONFIRMED | 0/2000 false in 7 fresh null designs (3 real unit structures), 0 failures; row-level 23 % under duplication |

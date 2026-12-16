# X4-CONFIRM — full result (CONFIRMATION, untouched OpenML CTR23 tasks; GATE_X4 = PASS)
Ran because GATE_X2 = PASS and GATE_X3 = PASS. 40/40 units ok (4 tasks × 10 seeds, IID design, locked X3 unit).

| Item | Verdict | Evidence |
|---|---|---|
| X4-C1 harm (CMM-betting deployed & T_eval gain < 0) | PASS | 0/40 (CP upper .072 ≤ .10) |
| X4-C2 mean CMM-betting gain ≥ 0 on 4/4 tasks | PASS | superconductivity +2.36, physiochemical_protein +.252, cpu_activity 0, grid_stability 0 |
| X4-temporal | NOT_RUN | no untouched temporal data |

**Caution:** C2 holds trivially on cpu_activity and grid_stability, where CMM never deployed (kept F 10/10). So the
positive confirmation is on SAFETY (0 harm) and on 2/4 tasks for UTILITY.

| task | oracle mean gain | CMM-betting deploy / harm / gain / captured | t-test (ref) deploy / gain | naive harm (recent_only_S, saber_global, retrain_HS) | SABER-X L_w 0/.25 cert |
|---|---|---|---|---|---|
| superconductivity | 4.44 | 5 / 0 / 2.36 / .50 | 9 / 4.13 | 10, 5, 0 | 2 / 0 |
| physiochemical_protein | .285 | 9 / 0 / .252 / .90 | 10 / .285 | 10, 3, 0 | 5 / 0 |
| cpu_activity | .273 | 0 / 0 / 0 / 0 | 6 / .121 | 9, 6, 0 | 0 / 0 |
| grid_stability | 5e-6 | 0 / 0 / 0 / 0 | 9 / 4.4e-6 | 10, 3, 0 | 0 / 0 |

PrPl-EB deployed 8/40, cv 3/40 (both below betting 14/40), confirming X3 E1/E2.

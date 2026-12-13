# A5b-TIGHT-BOUND — protocol (W2 dev follow-up of A5; locked before the dev run)

Owner request 13-12 ("cho chạy A5b"). Question: does a tighter predeclared loss bound restore power (A5 failed gate 4)
without breaking validity?
Change vs A5 (everything else identical: tasks, models, estimands, e-processes, gate, analysis): the clip/scale bound L
is computed on S only from the no-feature anchor's losses: binary L = max over S of (mean(y_S) − y)^2; regression
L = 0.99-quantile over S of (mean(y_S) − y)^2. Both losses are clipped at L (as in A5) — note this clipped estimand can
differ from the unclipped one; the xnull scenario is the check. New seeds 57,000,000 + 1000 task + 10 seed + scenario.
S0 smoke (seed 0, 8 units) before the lock already showed xnull FS on corporate_credit_rating and nba_shot_logs:
recorded here, gate unchanged. Gate = A5 gate (analyse_a5b.py): g1 >= 3 evaluable tasks; g2 xnull FS (aGRAPA) <= 4/80
and Wilson lower <= .05; g3 no subgroup harm; g4 >= 2 tasks with practical effect. PASS 1–4; FAIL if 1–3 fails;
INCONCLUSIVE if only 4 fails. Code sim_a5b.py (derived from A5 sim_a5.py; only L and seeds changed).

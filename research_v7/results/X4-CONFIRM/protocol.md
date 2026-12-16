# X4-CONFIRM — protocol (locked before the full run; gates C1/C2 copied unchanged from RESEARCH_DIRECTIONS_V7)
Runs only if GATE_X2 = PASS and GATE_X3 = PASS (else NOT_RUN). Tasks: superconductivity (OpenML 44964),
physiochemical_protein (44963), grid_stability (44973, leaky label `stabf` dropped), cpu_activity (44978); sha256 pinned in
research_v7/data/x4_tasks.py. IID design, seeds 0..9, unit = locked X3 unit. Disclosure: one smoke unit
(cpu_activity seed 0) was executed as a pipeline check before this lock (CMM-betting kept F); the rules below were fixed in
RESEARCH_DIRECTIONS_V7 before that and are not changed.
 C1: CMM-betting harmful deployments (selected != F and T_eval Huber gain < 0) over 40 units: one-sided 95% CP upper <= .10.
 C2: mean CMM-betting T_eval gain >= 0 on 4/4 tasks.
 GATE_X4 = PASS iff C1 and C2 and no failed units. REPORTED: deploy rate, captured oracle fraction, SABER-X L_w curve,
 other CMM variants. Temporal confirmation: NOT_RUN (no untouched temporal data).

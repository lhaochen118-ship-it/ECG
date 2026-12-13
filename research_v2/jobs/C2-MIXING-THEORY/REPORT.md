# C2-MIXING-THEORY — S0 + S1 report (13-12)

- Deliverable: THEORY.md — Counterexample 0 (perfect dependence: D10 false promotion 1/2), Proposition 2 (predictable
  conditional-drift envelope: exact anytime validity), Proposition 1 (beta-mixing, blocks + gaps, finite horizon:
  error <= alpha1 + (J-1) beta(g); anytime needs growing gaps). Both are direct corollaries of Ville / Berbee
  coupling — no novelty claim (R0-PRIOR: route 1 close to Abeles-Clerico-Flynn-Neu 2025).
- Protocol: protocol.md (locked, commit 8205a67). Code: check_c2.py.
- Cases run: counterexample 0 (1000 reps); two-state sign chain p in {.8, .95}: 300 null + 200 drift (+.1) reps,
  horizon 200; D10 vs route 2 (known rho_bar) vs route 1 (b = 5, gap from Prop. 1). Skipped: none.
- Results: counterexample 501/1000 (.501). Null p = .8: D10 93/300 (.31), route 2 1/300, route 1 0/300;
  p = .95: D10 197/300 (.66), route 2 1/300, route 1 0/300. Route-2 Monte Carlo E[M_T] = .19/.15 (<= 1).
  Power cost: with drift +.1, route 2 detects 2/200 and 4/200, route 1 0/200 — exact corrections under strong
  persistence leave almost no power at G = 200.
- Gate verdict: **PASS** (complete proofs with explicit constants; numerics consistent). Practical caveat: the
  envelopes (rho_bar, beta(g)) must be known in advance; estimated envelopes give no guarantee.
- Compute: seconds.
- Next permitted: C3 (temporal real data) is allowed by the C1 + C2 gates.

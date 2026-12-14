# C2-MIXING-THEORY — protocol (S0 theory + S1 toy checks, locked before run)

S0 deliverable: THEORY.md (statements, proofs, Counterexample 0, assumptions, constants, filtration, stopping time).
S1: check_c2.py — numerical checks listed in THEORY.md "S1 checks": counterexample 0 (1000 reps), sign chain
p in {.8, .95}, 300 null reps, horizon 200, methods D10 unchanged / route 2 (known rho_bar) / route 1 (b = 5, g from
Prop. 1 with alpha1 = alpha2 = .025, horizon 200); positive-drift variant (P(Z = +1 | stationary) shifted so the
drift is +.1) 200 reps for power; Monte Carlo mean of the route-2 supermartingale at T (should be <= 1).
Gate (PASS): complete proofs with explicit constants for both routes (done in THEORY.md, labelled non-novel) AND
S1 numerics consistent (routes 1-2 false promotion Wilson lower <= .05 in every null cell; D10 miscalibrated in the
counterexample). Otherwise FAIL. Exactness is claimed only under the stated known envelopes; nothing is claimed
for estimated envelopes.

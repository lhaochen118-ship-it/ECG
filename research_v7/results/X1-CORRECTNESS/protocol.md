# X1-CORRECTNESS — protocol (locked before full run)
Full: 10 chunks per test (PER_FULL in x1_correctness.py). alpha = .025.
Invariant tests (gate: 0 failures, 0 failed units): X1-01 LP == Gamma-expectile (rel err <= 1e-9), X1-02 Gamma=1 bit-equal
to V6 mean CS, X1-03 log-e monotone in theta, X1-05 Gruss dominance, X1-06 certify_x(Gamma=1) == V6 certify(L_w=0),
X1-07 LCB non-increasing in Gamma, X1-11 budget refusal / alpha allocation.
Calibration tests (gate: one-sided 95% Clopper-Pearson upper bound of miss rate <= alpha + .01 = .035):
X1-04 every (family, Gamma) cell separately (12 cells, 2000 sequences each, anytime over checkpoints 50..2000),
X1-08 CMM simultaneous coverage (K=4), X1-09 control-variate LCB, X1-10 PrPl-EB anytime coverage.
GATE_X1 = PASS iff all eleven PASS.

# B1-RESPONSE-CONTAM — protocol (S1, locked before run)
Question: is M1-ms (R0) or its Huber variant (R2) robust to RESPONSE contamination specifically, or was the V2 B2
signal (M1/SMAVE .46 under joint X+Y contamination) driven by the joint X/Y recipe?
Data `research_v3/jobs/B-CONTAM/bdata3.py`: y = cos(2u1)+.5tanh(2u2)+.3ε, u = xB, B random 2-dim. Training-only
scenarios: clean; t3 (x and noise t3/√3); yonly (η·n rows y += 10·sd(y)·±1, X untouched); xonly (η·n rows x ← N(0,5²),
y untouched); joint (both = V2 recipe). η ∈ {1%, 5%} for yonly/xonly/joint. Test: 10,000 clean Gaussian rows.
S0 (done before lock): unit tests `research_v3/tests/test_b.py` — Y-only leaves X bit-identical, X-only leaves y
bit-identical, joint changes both, test set clean; mimx default = mim R0 (bit-identical predictions).
Cells: 8 scenario×η × n {512,1024} × d {20,50} × seeds {0,1,2} = 96 data units (new seed base 96,000,000).
Arms (zero tuning; V2 defaults): R0 M1-ms, R2 Huber M1-ms, SMAVE, RMAVE, MLP-OPG (r=2 oracle for SDR arms), LGB.
Metrics: test MSE (primary), MAE, Huber risk, capture, fit time, divergence (non-finite or MSE > 10·Var(y_test)), RSS.
Regimes for the gate: response-only regimes = yonly × η {1,5%} × d {20,50} (4 regimes, 6 paired units each:
n × seeds). For each regime and each M1 arm A ∈ {R0, R2}: strongest baseline = baseline with the lowest geometric-
mean MSE in that regime; win = geometric-mean MSE ratio A/baseline < 1 with the paired 95% t-interval of the
per-unit log-ratio entirely < 0.
PASS: some A ∈ {R0, R2} wins in ≥ 2 of the 4 response-only regimes, AND A's clean-risk degradation ≤ 5%
(geometric-mean MSE A/R0 on the 12 clean units ≤ 1.05; trivially 1 for R0), AND 0 divergences of A.
RESTRICTED: wins only in joint (or xonly) regimes → any claim is limited to that regime; no response-only claim.
FAIL: otherwise. S2 (n {2048,4096}, d {50,100}, 5–10 seeds) only for ≤ 2 regimes with a signal, own protocol.
Same regime-grid analysis is reported for xonly, joint, t3 (descriptive, same rule). Cap: 2 Kaggle CPU kernels × 2 h.

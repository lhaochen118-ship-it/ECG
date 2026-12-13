# A1-DUAL-REFERENCE — protocol (S0+S1, locked before run)

Labels: SAFE_REPAIR (SR) = candidate beats the incumbent; FEATURE_SIGNAL (FS) = candidate beats the pre-declared
no-feature anchor (intercept = mean of development y). Both on the cluster-average gain estimand, alpha = .05
one-sided each, grid mixture e-process (D10) over validation groups in random order.
Data (research_v2/lib/groupsim.py): 10 features N(0, I); y = s*X beta + b_g + e, ICC = .3, beta on features 0-2
with signal variance 1.0 when present. Development S and validation V are independent group samples of equal G.
Loss: squared error clipped to [0, L], L = 2 * var(y_S); Z_g = mean_i (l_ref - l_cand)/L in [-1, 1].
Truth per rep: cluster-average gains vs incumbent and vs anchor on 2000 fresh validation-distribution groups.
Scenarios: S1 X-null, overfit incumbent (1-NN on all features) vs candidate ridge(lambda = 10 n);
S2 X-null, stable incumbent ridge(lambda = 10 n) vs candidate OLS-like ridge(lambda = 1e-3) that learns noise;
S3 genuine signal: incumbent ridge on feature 0 only, candidate ridge(lambda = 1) on all features;
S4 shifted signal: signal present in S, sign flipped in V and in the truth draw; incumbent = ridge on feature 0,
candidate ridge(lambda = 1) on all.
Arms: A incumbent-only (D10; its promotion is what a reader may misread as feature evidence);
B dual-reference (SR and FS tests, promote iff both; intersection-union, no correction);
C anchor-only (FS test); D conservative dual (single test vs reference 0.5*(incumbent + anchor), pre-declared w);
E row-level naive dual (rows as units, random order; negative control).
Scale S1: G in {30, 60}; sizes balanced (m = 10) and 1:10 (m in {3, 30}); 300 reps per scenario x G x sizes.
All learners deterministic (no learner seeds needed; protocol's 3-seed rule is not applicable). S0: 20 toy reps
per scenario checking no V row is used to fit any model and that truths have the expected signs.
Metrics: false SR (SR claimed, true gain vs incumbent <= 0), false FS (FS claimed, true gain vs anchor <= 0),
"misread" rate of A (A promotes while true gain vs anchor <= 0), power per label, median stopping group,
mean true gains.
Gate (PASS): (i) B and C false-FS calibrated (Wilson lower <= .05) in every S1/S2/S4 cell; (ii) A's misread rate in
S1 materially above alpha (Wilson lower > .05) in at least one cell — i.e. the semantic gap is real; (iii) B keeps
power for FS in S3 at G = 60 of >= .5 in balanced sizes. If (ii) fails, dual-reference only costs power: FAIL (stop
branch). E is expected to be miscalibrated in 1:10 sizes (negative control, not part of the gate).

S0 design calibration (13-12, before lock; recorded, not a result): with signal variance .5 and L = 4 var(y_S) the
positive control S3 had 0/20 FS detections at G = 60 (mean Z ~ .05), i.e. the cell measured nothing. A 2x2 probe
(signal .5/1/2 x L = 2/4 var) on S1 + S3 only, 20 reps, G = 60, chose signal 1.0 and L = 2 var(y_S) (S3 FS 18/20,
SR 2-6/20; S1 unchanged). No S2/S4 or null cell was looked at for this choice. S0 checks: models are fitted only on
S arrays (code: models(sc, XS, yS)); truth signs as expected (S1 gain vs incumbent > 0, vs anchor ~ -1e-4; S2 < 0;
S3 > 0 both; S4 < 0 both).

## S2 (added 13-12 after S1 PASS; locked before the S2 run)
G in {60, 100, 200}; sizes bal, 1:10, 1:50 (m in {2, 100}); 2,000 reps for X-null S1/S2, 500 for S3/S4; truth on
500 fresh groups (X-null scenarios: "no feature signal" also holds by design — reported as xnull fields);
seed offset 900,000; 4 worker processes. Gate S2 = S1 gate with the positive-control power read at G = 100 balanced.

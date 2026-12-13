# A3-POWER — protocol (S0+S1, locked before run)

Question: can a valid betting strategy improve the power / stopping time of D10's fixed-grid mixture without losing
calibration? Estimand: cluster-average gain; unit = group; Z_g = mean_i z_gi in [-1, 1]; H0: E[Z_g] <= 0; alpha = .05
one-sided; group order random; no tuning on the simulated validation data (all method constants fixed below).

Data (synthetic, S1): row z_gi = clip(s*(delta + b_g + e_gi), -1, 1), s = .25, b_g ~ N(0, ICC), e_gi ~ N(0, 1-ICC).
Under delta = 0 the clipped law is symmetric, so E[Z_g] = 0 exactly (boundary null).
Factors: G in {50, 100}; delta in {0, .2, .5}; sizes balanced (m=20) or 1:50 (half m=2, half m=100, random order);
ICC in {0, .6}. Reps: 300 per null cell, 200 per alternative cell. Seeds: cell index * 1e6 + rep.

Methods (research_v2/lib/eproc.py; constants fixed): grid (D10 baseline, geomspace(.005,.9,20)); fixed (lambda=.2);
agrapa (cmax=.9, prior mean 0 / var .25); ons (lambda in [0,1/2]); ebcs (WSR PrPl-EB, c=.5, on (Z+1)/2);
seqfix (Hoeffding at looks G/4, G/2, G with alpha/3 each; valid only at those looks).
Sequential methods are run on a horizon of 400 groups so that P(stop <= G) gives power at G and the 80th
percentile of the stop gives groups-to-80%-power (N80); seqfix is run separately at each G.

Primary metrics: null rejection count/total + Wilson 95% CI per method x null cell; power at G=100, delta=.2 (4
size x ICC cells); N80 at delta=.2.
Calibration rule: a method is "miscalibrated" in a cell if the Wilson lower bound of its null rejection rate > .05.
Gate (PASS): some method is calibrated in all null cells AND (mean power gain over the four G=100, delta=.2 cells
>= 15 percentage points vs grid OR median N80 reduction >= 25% vs grid). FAIL otherwise (keep D10, report negative).
INCONCLUSIVE if the best method's gain CI straddles the threshold by MC error only (reported, not used to pass).
S2 (2000 null / 500 alt reps at G = 100, 200, <= 3 best methods) only after PASS.
Not run: CS width for betting methods (only EB-CS produces an explicit CS; its final lower bound is reported).
Artifacts: raw/s1.jsonl (one line per cell x method), analyse_a3.py, A3_TABLES.md, verdict.json, REPORT.md.

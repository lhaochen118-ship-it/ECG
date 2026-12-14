# E2-POSITIVE-CONTROLS — REPORT (S1)
Verdict: **FAIL** (locked gate; (1) and (2) fail). 120/120 units ROW, 0 failures, 0 harmful.
- (1) at n=2000 CRB/base = 1.000 (lin), 1.000 (pair), 1.000 (extrap), .999 (sin): 0/4 structures ≤ .95.
- (2) only 2 certified steps at n=2000 (both PAIR, in the sin structure) → family share 0.
- CRB almost never certifies (mean steps 0–0.8 per unit): the LightGBM base on S already captures most of each
  structure, and the remaining gain is too small for V (40% of n) to certify at α = .05.
- The real cost is the hold-out: CRB vs LGB_full (all rows) log +.066 (CI .048, .089) at n=2000; per structure
  CRB/LGB_full 1.02–1.17. Since CRB rarely moves off the base, CRB ≈ "LightGBM on 60% of the data".
- The uncertified path helps only on lin/extrap at n=500 (.93, .96) and is neutral or worse elsewhere.
Consequence (plan): FAIL on (1) → stop track E before E3. Together with E1, the evidence is that on a strong
tree base the certified residual adds safety but almost no accuracy, at the price of the V hold-out.

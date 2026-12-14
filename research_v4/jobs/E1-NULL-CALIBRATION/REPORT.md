# E1-NULL-CALIBRATION — REPORT (S1)
Verdict: **FAIL** (locked gate; (1) and (2) fail). 608/608 units ROW, 0 failures, no-op bit-identity holds.
Kaggle CPU e14 ×2 + e15 ×2, 34–42 min per kernel.
- (1) perm any certified step **33/400** (Wilson .059–.114) > .05. (2) perm harmful **32/400** (upper .111) > .03.
  Concentrated in diamonds n=2000 (21/25), bike/california/ames n=2000 (2–4 each), diamonds n=500 (3); 0 on the
  other tasks and at n=500 elsewhere.
- (3) teach harmful **0/208** (upper .018) — passes; 17/208 units certified, all helped (CRB/base log −.005,
  CI −.009, −.002). (4) passes.
- Value of certification (reported): the uncertified proposed path would be worse than the base on 387/400 perm and
  117/208 teach units.

## Diagnosis (post hoc, does not change the verdict)
Re-fit of 6 certified diamonds perm units (n=2000): the certificate is **correct for the loss it certifies** — test
Huber loss of CRB is 2–7% lower than the base in all 6 — but test MSE is 1.7–6.8% higher.
Cause: loss mismatch. CRB certifies Huber loss (EGC default, δ = 1.345·MAD); the LightGBM base is trained with
squared loss; the gate and metric are RMSE. On a skewed, permuted target (diamonds price) a Huber-optimal
correction (moving predictions toward the conditional median) is a real Huber improvement and an RMSE loss.
So the e-process is not invalid; the certified hypothesis ("lower Huber risk") is not the one the gate measures
("lower squared risk"). The no-structure null in E1 is a null for MSE, not for Huber.
Fix for a re-run (needs owner approval; fresh seeds, new lock): certify with `ClippedSquaredLoss` (already in
ecl/losses.py) so certified loss = base training loss = metric.

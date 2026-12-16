# X2-SYNTH — full result (locked protocol; GATE_X2 = PASS; 11 PASS, 2 REPORTED)

46 V6 W2 designs replayed with V7 seeds (2000 reps; 1000 if n ≥ 5000; 82 000 reps total). Each rep certifies the same
data with V6 SABER (Grüss κ, h=1) and SABER-X (expectile CS, Γ = e^{L_w}). 0 failed units.

## Gate
| Item | Result |
|---|---|
| G1 pooled FC over in-theorem null designs | 0/32 000 (CP upper 9.4e-5 ≤ .025) PASS |
| G2 per-design FC at confidence 1−.05/42 | no in-theorem design above .035 (all FC = 0) PASS |
| G3 P-X1 power on tilt alternatives | L_w .25: 1.000, L_w .5: .989 (V6: 0 and 0) PASS |
| G4 power retention where V6 ≥ .8 | identical deploy rate on every design (L_w = 0 → Γ = 1 → bit-identical CS) PASS |
| G5 failed units / inactive-bin deployment | 0 / 0 PASS |

## Per test
| Test | Verdict | Key numbers (SABER-X; V6 in brackets) |
|---|---|---|
| S1-01 null / nullB | PASS | 0 certificates in 10 000 reps [0] |
| S1-02 hetnull | PASS | 0/5000 [0] |
| S1-03 ratio-17 | PASS | alt deploy 1.0 at n=500/2000/5000; nullB 0/2000 |
| S1-04 tilt (declared envelope) | PASS | alt L_w .25/.5/1.0: 1.000/.989/.016 [0/0/0]; null 0/6000 FC; Γ* on alt mostly 1.5–2 |
| S1-05 beyond envelope | REPORTED | 0 certificates both methods; Γ* 0 in 99% reps |
| S1-06 concept drift (outside theorem) | REPORTED | drift .3: deploy 1.0, FC 1/2000 (both), LCB > truth 1627/2000; drift .8: **FC 2000/2000 for both methods**; Γ* = 1.5 in 96% reps → sensitivity flags fragility but cannot detect drift (N1) |
| S1-07 hole | PASS | deploy 1.0, FC 0 |
| S1-09 one bin | PASS | deploy .446/1.0/1.0, FC 0 |
| S1-10 mixed | PASS | deploy .936/1.0/1.0, FC 0 |
| S1-12 high variance | PASS | alt .354/.992, nullB 0 |
| S1-14 high noise | PASS | A .654/.99/1/1, B .02/.071/.353/.974; FC 0 |
| S1-19 useless G | PASS | G≡0 0/2000, G≡.001 0/2000 for both (V6 W2 had 2/2000 on V6 seeds: rare CS-miss event, not reproduced with V7 seeds) |
| S1-20 J=8 naive allocation | PASS | 0/2000 |

Conclusion: at L_w = 0 SABER-X equals V6 exactly; for L_w > 0 the expectile penalty replaces Grüss and turns
power 0 → ≈1 on the declared tilt envelope with no false certificate. Runtime ~3% slower than V6 per certify.
Concept drift remains undetectable without target labels (as N1 predicts).

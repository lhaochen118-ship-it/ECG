# X2-SYNTH — protocol (locked before full run)
Replay of the V6 W2 designs (S1-01,02,03,04,05,06,07,09,10,12,14,19,20; 46 designs; 2000 reps, 1000 if n >= 5000; seeds
make_rng(test, rep, "full|design")). Each rep certifies the SAME data with V6 SABER (design L_w, h=1) and SABER-X
(Gamma = exp(L_w)). False certificate (FC) = deploy with exact target gain of selected scales <= 0.
In-theorem designs = all except S1-05 (beyond declared envelope) and S1-06 (concept drift: Theorem X1 covers joint shift
only through the declared Gamma; drift .3/.8 at Gamma=1 is outside).
Null designs = design_id contains "null" or starts with "G_" (truth <= 0 for every scale vector).
Gate GATE_X2 = PASS iff all of:
 (G1) pooled FC over null designs: one-sided 95% CP upper <= alpha = .025;
 (G2) per in-theorem design FC: CP upper at confidence 1 - .05/m (m = number of in-theorem designs) <= alpha + .01;
 (G3) P-X1: SABER-X deploy rate >= .5 on tiltalt_Lw0.25 and tiltalt_Lw0.5;
 (G4) power retention: on every design with V6 deploy rate >= .8, SABER-X deploy rate >= V6 rate - .05;
 (G5) no failed units; LCB coverage reported (x_lcb_viol rate), inactive-bin deployments must be 0.
REPORTED (no pass/fail): S1-05 and S1-06 FC of both methods, Gamma* distribution (S1-04/05/06), runtime.

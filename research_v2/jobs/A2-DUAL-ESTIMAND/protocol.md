# A2-DUAL-ESTIMAND — protocol (S0+S1, locked before run)

Estimands (row gain d_gi = loss(reference) - loss(candidate) in [-1, 1], L = 1):
cluster-average Delta_C = E[(1/N_g) sum_i d_gi]; participant-average Delta_P = E[sum_i d_gi] / E[N_g].
Data: d_gi = mu(N_g) + u_g + e_gi with u_g ~ U(-.2,.2), e_gi ~ U(-.3,.3), |mu| <= .45, so |d| < 1 (no clipping);
truths computed exactly from the size law: Delta_C = E[mu(N)], Delta_P = E[N mu(N)]/E[N].
Size designs (G groups, iid sizes): S1 balanced N=10; S2 two-point N in {5,100} w.p. 1/2; S3 truncated lognormal
N = clip(round(exp(Normal(log 10, 1))), 2, 200), N_max = 200; S4 truncated Zipf P(N=k) prop. k^-1.5, k = 2..100,
N_max = 100 (ratio 1:50); S5 = S2 sizes with a WRONG assumed N_max = 50.
mu(N) = a + b*h(N), h = standardised log N. Cells per design: nullC (Delta_C = 0, Delta_P > 0), nullP (Delta_P = 0,
Delta_C > 0), alt (both > 0, a = .05, b = 0); S2 also "reversal" (mu(5) = .40, mu(100) = -.05: Delta_C = +.175,
Delta_P = -.0286). S1 (balanced): null (both 0) and alt. S5: reversal and nullP under the wrong cap.
Methods (alpha = .05 one-sided each direction; grid mixture e-process of research_v2/lib/eproc.py):
 C-ep: Z_g = (mean_i d_gi) (tests Delta_C <= 0; and -Z_g for Delta_C >= 0).
 P-ep: Z_g = (sum_i d_gi)/N_max (tests Delta_P <= 0 / >= 0); valid when N_g <= N_max (proof in THEORY.md).
 P-ep-clip (S5 only): wrong N_max, Z clipped at -1 (naive); P-ep-halt (S5 only): wrong N_max, stop without
   rejection at the first N_g > N_max; P-ep-trunc (S5 only): only groups with N_g <= N_max are used.
 row-naive: grid e-process over rows in random order, z = d (targets Delta_P but ignores clustering).
 boot (diagnostic, fixed sample at G): cluster bootstrap 1000 resamples, one-sided 95% percentile bounds for
   Delta_C and for the ratio Delta_P.
 CS (C-ep, P-ep): two-sided 95% confidence sequence at G by inverting the one-sided tests over c in a 81-point grid
   on [-.4, .4] (alpha/2 per side; increment scale (1+|c|) resp. N_max(1+|c|)); width and sign recovery reported.
Scale S1: G in {50, 100}; 300 reps per cell. Seeds: 2e6*(cell+1) + rep.
Primary metrics: false rejection count/total + Wilson CI of each method for its own estimand's null; sign recovery
in the reversal cell (C-ep rejects Delta_C <= 0; P-ep rejects Delta_P >= 0 or at least does not reject Delta_P <= 0).
Gate (PASS): C-ep and P-ep calibrated (Wilson lower <= .05) in every null cell of their own estimand, and the
reversal is identified correctly in sign (C positive; P not positive) in >= 80% of reps at G = 100 for C-ep and with
P-ep false "Delta_P > 0" rate calibrated; S5 must show the failure of the naive wrong-cap methods or their guard.
FAIL otherwise. S2 only after PASS.
Theory deliverable: THEORY.md (bounded participant increment; what fails without N_max). This is a direct
corollary of Ville's inequality for bounded increments — no novelty claim.

## S2 (added 13-12 after S1 PASS; locked before the S2 run)
G in {100, 200}; 2,000 reps for null cells, 500 for alt/reversal cells; seed offset 555. Gate S2 = S1 gate with
the reversal read at G = 200.

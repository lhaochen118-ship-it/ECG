# A4-ADAPTIVE-SEARCH — protocol (S0+S1, locked before run)

Question: can K candidates x C checkpoints be searched while keeping family-wise false promotion <= alpha = .05?
Incumbent = no-feature anchor (mean of development y), so SR = FS here; estimand cluster-average; grid e-process.
Data: groupsim (10 features, ICC .3), G_S = G_V = 60 groups of 10 rows; truth on 2000 fresh groups.
Candidate families (fit/defined on S only):
 N1 no-signal: y independent of X; candidate k = ridge on a random 3-feature subset (subset drawn from the rep seed,
   not from data); checkpoints C=1: lambda = 1; C=3: lambda in {100, 10, 1}.
 N2 overfit search (near-null): pred = mean(y_S) + eps_c * tanh(x . w_k), w_k ~ N(0, I/10) from the seed,
   eps in {.2} (C=1) or {.05, .1, .2} (C=3); true gain = -eps^2 E tanh^2 < 0 but close to 0.
 N3 duplicates: K identical copies of the N2 candidate k=0 (K = 5 only).
 POS positive control: y = X beta (features 0-2, signal variance 1.0); candidate 0 uses subset {0,1,2}, others random.
Arms: (i) naive: pick the model (of K*C) with the lowest V loss, test it at alpha on the same V (negative control);
(ii) S-only frozen path: pick candidate by lowest S loss at its last checkpoint, test its C checkpoints at alpha/C,
promote the certified checkpoint with the largest final log-wealth; (iii) alpha/(K C): test all, promote the
certified model with the largest final log-wealth; (iv) prequential: at group t use the model with the lowest
cumulative V loss on groups < t (predict-before-reveal), one grid test at alpha. (iv)'s claim is about the online
policy; we also report how often the frozen final pick (lowest cumulative V loss at the end) has true gain <= 0
when (iv) rejects — no certificate is claimed for it.
Scale S1: K in {1, 5}, C in {1, 3}; N1, N2 (all K, C), N3 (K = 5); POS; 300 reps per cell. Deterministic learners.
Metrics: FWER (promoted model has true gain <= 0) count/total + Wilson CI; power (POS: promoted model has true gain
> 0); for (iv) policy rejection rate and frozen-pick false rate.
Gate (PASS): (ii) and (iii) FWER calibrated (Wilson lower <= .05) in every null cell, (iv) policy rejection rate
calibrated in N1/N2/N3 (policy has true gain <= 0 there since every model does), no leakage (code review: (ii) uses
S only; (iv) uses only groups < t). K = 20 / C = 5 only at S2 and only if K = 5 / C = 3 stays calibrated.
If adaptive (iv) is not calibrated, the paper is restricted to the frozen S-only path.

## S2 (added 13-12 after S1 PASS; locked before the S2 run)
S1 nulls were uninformative (no arm, not even naive reuse, made a false promotion). S2: search-overfit N2 and
duplicates N3 with K in {5, 20} x C in {3, 5} (C = 5: lambda {1000, 100, 10, 1, .1}, eps {.025, .05, .1, .15, .2}),
2,000 reps; POS 500 reps; seed offset 700,000. Gate S2 = S1 gate. If the naive control again makes no false
promotion, the cells are reported as uninformative for selection effects (no claim that adaptive search is safe
in general).

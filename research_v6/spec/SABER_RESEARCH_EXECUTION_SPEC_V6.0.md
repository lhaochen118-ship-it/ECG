# SABER Research Execution Specification V6.0

**Project:** ECG / EGC — Certified Residual Adaptation  
**Proposed method:** SABER — Support-Aware Binwise E-process Residual Adaptation  
**Repository:** https://github.com/lhaochen118-ship-it/ECG  
**Audited `main` HEAD:** `0b3b08f9497a10b89a0f741b75faa31c5f042dcc`  
**Status:** research proposal and execution specification only. No V6 implementation or V6 experiment has been run.  
**Date:** 15 December 2026

---

## 0. Executive decision

Do not continue V5 by independently scaling the old E, P and S tracks.

Retain the validated parts:
- frozen base model;
- S-only residual path, selected by cross-fitted risk;
- bounded loss-difference certificate;
- betting/e-process machinery;
- explicit support and distribution-shift assumptions.

Retire the old P track as a standalone contribution. Its IUT was valid, but P2 accepted no patch in 50 real-data units. Retire the old S pointwise density-ratio envelope as the main method. It was valid under registered assumptions but had near-zero power in the original high-noise designs and accepted no robust update in 40 real-data units.

The new main candidate is **SABER**:

1. Learn one residual direction/path using H and S only.
2. Freeze the path before looking at validation labels.
3. Define a finite partition using pre-registered metadata or independent unlabeled design data.
4. Convert the global residual correction into a local policy with one shrinkage scale per bin.
5. Construct simultaneous, anytime-valid lower confidence sequences for every registered bin/scale pair.
6. Estimate target bin masses from independent unlabeled target covariates.
7. Compute a worst-case target improvement lower bound by a linear program over the target-mass confidence set.
8. Disable the patch in unsupported or insufficiently evidenced bins.
9. Deploy only when the target-risk lower bound passes the registered margin.

### What SABER is not claiming

E-processes, betting confidence sequences, covariate-shift weighting, local abstention, and Learn-then-Test are not new. The candidate contribution is the particular combination of:
- a finite-sample transfer bound for conditional patch improvement under bounded within-bin density-ratio oscillation;
- post-selection-valid local residual shrinkage;
- target-mass uncertainty handled by a sharp binwise robust LP instead of a pointwise worst-case importance-weight envelope;
- support-aware local deployment;
- a two-resource sample-complexity characterization for certifying improvement over a frozen base.

The last item is a research target, not an established theorem. If it cannot be proved or is already covered by prior art, remove it from the contribution claims.

No researcher can honestly guarantee a 90% NeurIPS acceptance probability. This specification instead imposes explicit novelty, theorem, power, baseline and confirmation gates. A failed gate must lead to a narrower claim or termination—not post-hoc threshold tuning.

---

## 1. Repository audit and evidence ledger

### 1.1 Current repository state

The current `main` branch is at:

`0b3b08f9497a10b89a0f741b75faa31c5f042dcc`

Read these source-of-truth files before implementation:
- `research_v5/FINAL_REPORT_V5.md`
- `research_v5/STATUS_V5.md`
- `research_v5/HANDOFF_V5.md`
- `research_v5/results/E3b-REAL/FULL_RESULT.md`
- `research_v5/results/E3-REAL/RED_FLAG_SCREENING.md`
- `research_v5/results/P2-REAL/REPORT.md`
- `research_v5/results/S2-REAL/REPORT.md`
- `research_v4/jobs/V4-R0-PRIOR/NOVELTY_MATRIX_V4.md`
- `research_v4/jobs/V4-R0-DATA/DATA_V4.md`

### 1.2 V5 evidence that must not be overwritten

| Result | Observed evidence | Research consequence |
|---|---|---|
| E0 correctness | E0-01..14 PASS | Retain frozen-base, split and prediction-equality contracts |
| E1 direct null | 35,000 direct replications; registered null checks passed | Retain betting certificate, but do not call it novel |
| E2 positive controls | 3/4 core structures passed at n=2,000; PAIR XOR only 25% certified | Restrict first paper to supported residual structures |
| E3 temporal red flag | Bike n=2,000 certified 5/5 but target Huber gain about -1.54 | Certificate on V does not automatically transfer to a different target distribution |
| E3b full | 3/8 tasks positive; median gain 0; retrain at least as good in 6/8 | Reject broad “better than retraining” claim |
| E3b safety | 0/66 certified updates harmful on T; one-sided CP upper bound .044 | Safety mechanism is promising when V and T share the registered distribution |
| P2 real | 0/50 accepted; all abstained | Retire all-groups IUT as a main method |
| S1 simulation | Strong coverage, but pointwise-envelope power near zero for D∈{-1,+1}, J≥4 | Replace pointwise envelope |
| S2 real | 0/40 robust certifications; W_max 1.35–5.7 | Do not continue old ratio-envelope design |

Two temporal development results are worth investigating:
- `bike_sharing_dc`: CRB_cert gain about +0.717; retrain_HS about +0.004.
- `wind_ireland`: CRB_cert gain about +0.190; retrain_HS about +0.142.

These are two development tasks, not independent confirmation. They do not justify a general temporal-adaptation claim.

### 1.3 Main lessons

1. The V5 certificate is meaningful for its declared validation distribution. It does not automatically protect a later target distribution.
2. The main real-data bottleneck is power, not null calibration.
3. A global clipping bound can be far larger than the actual local improvement.
4. Pointwise worst-case weighting can be unnecessarily pessimistic because it lets each validation observation choose an independently adverse weight, ignoring shared bin-mass constraints.
5. Requiring every subgroup to pass is not appropriate when the scientific estimand is global target-risk improvement.
6. The E3b baseline set is incomplete for a temporal-adaptation claim. Recent-only and recency-weighted retraining are mandatory.
7. The novelty matrix predates several 2026 papers and must be updated before any novelty claim.

---

## 2. Research question and estimand

Given:
- a frozen base predictor F trained on historical data;
- a residual correction G learned on update data;
- labeled source validation data;
- unlabeled target covariates;
- no target labels available for training or certification;

can we choose a local residual patch that improves target-distribution risk with finite-sample, anytime-valid confidence, while refusing to patch regions without adequate support?

### 2.1 Data roles

All data roles are disjoint by row, subject, group and time block where relevant.

| Symbol | Data | Permitted use |
|---|---|---|
| H | Historical labeled data | Fit frozen base F only |
| S | Update labeled data | Fit residual path G; choose path/family; choose clipping caps |
| U_S^design | Unlabeled source covariates | Partition design and support diagnostics |
| U_T^design | Unlabeled target covariates | Optional partition design; must be split from target-mass sample |
| U_T^mass | Independent unlabeled target covariates | Estimate target bin masses q |
| V | Labeled source validation data | Estimate binwise patch gains and certify local scales |
| T | Sealed target labeled data | Final evaluation only; never tune or select |

If bins are fixed by domain metadata before the study, design samples may be unnecessary. If bins are learned from unlabeled data, use independent design and mass samples.

### 2.2 Target risk improvement

For loss \(\ell\) and fixed patch policy \(f_{\mathbf a}\):

\[
D_{\mathbf a}(x,y)=\ell(y,F(x))-\ell(y,f_{\mathbf a}(x)).
\]

Positive D means improvement. The target estimand is:

\[
\Delta_T(\mathbf a)=
\mathbb E_{(X,Y)\sim P_T}[D_{\mathbf a}(X,Y)].
\]

The primary certificate tests:

\[
H_0:\Delta_T(\mathbf a)\leq\gamma
\quad\text{versus}\quad
H_1:\Delta_T(\mathbf a)>\gamma.
\]

Use \(\gamma=0\) for strict improvement in the first protocol. A nonzero margin requires a separately locked protocol.

A Huber certificate is not an RMSE or MSE certificate. RMSE/MAE may be reported only as secondary metrics.

---

## 3. SABER model

### 3.1 Frozen base and S-only residual path

Fit \(F=\operatorname{FitBase}(H)\), freeze it, and record its model hash and prediction hash.

Using S only:
1. K-fold cross-fit the complete residual learner.
2. Propose residual blocks from the existing candidate library.
3. Select family and path length by S-only OOF risk.
4. Fit the selected path on all S.
5. Store one fixed residual function G.
6. Compute per-bin clipping caps \(M_j\) using S only.

**Do not call V5 `FrozenBaseCRB.fit_frozen(F,S,V,y_V)` as the SABER path builder.** It consumes V for global certification. SABER needs a path-only builder whose API has no `y_V` argument. V labels are reserved for simultaneous local-scale confidence sequences.

### 3.2 Partition and support gate

Let \(\mathcal B=\{B_1,\ldots,B_J\}\) be a finite, disjoint partition.

The partition must be pre-registered or chosen from independent unlabeled design data before U_T^mass and V labels are examined.

Define an active-bin rule using source support evidence and S training counts, for example:

\[
A_j=\mathbf 1\{p_{S,j}^{L}\geq p_{\min}
\text{ and }n_{S,j}\geq n_{\min}\}.
\]

Thresholds are fixed before V labels. If \(A_j=0\), patch is disabled in bin j and the deployed predictor equals F there.

A finite sample cannot prove arbitrary continuous support coverage. The theorem also requires the explicit overlap and ratio-regularity assumptions in §4.

### 3.3 Local patch policy

Use a finite scale grid:

\[
\mathcal A=\{0,0.25,0.5,0.75,1\}.
\]

The grid is fixed before V labels.

For x in bin \(B_j\):

\[
f_{\mathbf a}(x)=F(x)+
a_j A_j\operatorname{clip}(G(x),-M_j,M_j).
\]

Here \(a_j=0\) is exact fallback to F.

For each bin and scale:

\[
D_{j,a}(x,y)=\ell(y,F(x))-
\ell(y,F(x)+a A_j\operatorname{clip}(G(x),-M_j,M_j)).
\]

If loss is L-Lipschitz in prediction:

\[
|D_{j,a}|\leq B_{j,a}:=L a M_j.
\]

For repository Huber loss, L is the registered Huber delta. Huber delta and M_j are fixed using H/S only.

### 3.4 Source and target bin means

\[
\mu_{S,j}(a)=E_S[D_{j,a}\mid X\in B_j],
\quad
\mu_{T,j}(a)=E_T[D_{j,a}\mid X\in B_j].
\]

Let \(q_j=P_T(X\in B_j)\), \(\sum_jq_j=1\). Then:

\[
\Delta_T(\mathbf a)=\sum_jq_j\mu_{T,j}(a_j).
\]

---

## 4. Assumptions and transfer theorem

**A1. Covariate shift**

On active bins:

\[
P_T(Y\mid X)=P_S(Y\mid X).
\]

If this fails, the theorem does not apply. Concept shift is a registered negative-control stress test.

**A2. Active-bin support overlap**

For every active bin:

\[
P_T^X(\cdot\mid B_j)\ll P_S^X(\cdot\mid B_j).
\]

Unsupported bins must have patch scale zero.

**A3. Bounded within-bin log-density-ratio oscillation**

Let \(w(x)=dP_T^X/dP_S^X(x)\). For each active bin assume:

\[
0<a_j^w\leq w(x)\leq b_j^w<\infty,
\quad
\frac{b_j^w}{a_j^w}\leq\exp(L_wh_j),
\]

where h_j is the registered bin diameter under the registered metric and L_w is fixed before V labels.

Exact piecewise-constant density ratio is the special case \(L_wh_j=0\).

If L_w is estimated, construct a valid upper confidence bound from independent data and add its failure probability \(\delta_w\) to the total error budget. Do not choose L_w after seeing V labels.

### Theorem T1 — Conditional target-risk transfer

For a fixed bin j and scale a, under A1–A3 and \(|D_{j,a}|\leq B_{j,a}\):

\[
\boxed{\mu_{T,j}(a)\geq\mu_{S,j}(a)-\kappa_{j,a}}
\]

where:

\[
\boxed{\kappa_{j,a}=
\frac{B_{j,a}}2\left(\exp(L_wh_j)-1\right).}
\]

**Proof obligation.** Let \(m(x)=E[D_{j,a}\mid X=x]\). Under covariate shift m is shared by source and target:

\[
\mu_{T,j}-\mu_{S,j}
=
\frac{\operatorname{Cov}_S(w(X),m(X)\mid B_j)}
{E_S[w(X)\mid B_j]}.
\]

Since \(m\in[-B_{j,a},B_{j,a}]\), Grüss gives:

\[
|\operatorname{Cov}(w,m)|
\leq\frac{(b_j^w-a_j^w)(2B_{j,a})}{4}.
\]

Also \(E_S[w\mid B_j]\geq a_j^w\). Hence:

\[
|\mu_T-\mu_S|
\leq\frac{B_{j,a}}2
\left(\frac{b_j^w}{a_j^w}-1\right)
\leq\kappa_{j,a}.
\]

State measurability and conditional-support details. A numerical experiment is not a proof.

### Theorem T2 — Exact-bin special case

If w is constant almost everywhere within each active bin, then:

\[
\mu_{T,j}(a)=\mu_{S,j}(a).
\]

This is not a general covariate-shift result.

### Theorem T3 — Huber displacement bound

If Huber loss is L-Lipschitz in prediction and the patch displacement is bounded by \(aM_j\), then:

\[
|D_{j,a}|\leq LaM_j.
\]

The certificate and deployment predictor must use the exact same clipping expression.

---

## 5. Anytime-valid binwise confidence sequences

For a fixed bin j, scale a and candidate null mean \(\theta>-B_{j,a}\), define:

\[
Z_i(\theta)=\frac{D_{j,a,i}-\theta}{B_{j,a}+\theta}.
\]

Since \(D_{j,a,i}\geq-B_{j,a}\), \(Z_i(\theta)\geq-1\).

For fixed \(\lambda\in[0,1]\):

\[
M_n^\lambda(\theta)=
\prod_{i=1}^n(1+\lambda Z_i(\theta)).
\]

Under the conditional-mean null
\(E[D_{j,a,i}\mid\mathcal F_{i-1}]\leq\theta\),
each factor has conditional expectation at most one. Thus M is a nonnegative supermartingale.

Mix over a fixed lambda grid:

\[
E_{j,a,n}(\theta)=
\sum_{\lambda\in\Lambda}\pi_\lambda M_n^\lambda(\theta),
\quad \pi_\lambda>0,\quad\sum_\lambda\pi_\lambda=1.
\]

Define:

\[
L_{j,a,n}=
\sup\{\theta\in(-B_{j,a},B_{j,a}]:
E_{j,a,n}(\theta)\geq1/\alpha_{j,a}\}.
\]

If the set is empty, return \(-B_{j,a}\). For a=0, return exact lower bound 0 and do not run an e-process.

Monotonicity follows from:

\[
\frac{\partial}{\partial\theta}
\frac{D-\theta}{B+\theta}
=
-\frac{B+D}{(B+\theta)^2}\leq0.
\]

Use bisection to invert the process.

### Theorem T4 — Simultaneous anytime coverage

If each bin stream is iid conditional on the bin (or satisfies the declared conditional-mean supermartingale condition), then:

\[
P(\forall j,a,n:L_{j,a,n}\leq\mu_{S,j}(a))\geq1-\alpha
\]

provided \(\sum_{j,a}\alpha_{j,a}\leq\alpha\).

Proof obligations:
1. nonnegative betting factor;
2. conditional expectation at most one;
3. mixture supermartingale;
4. Ville inequality;
5. monotonicity in theta;
6. inversion event implies crossing at the true mean;
7. union bound across registered bin/scale pairs;
8. explicit filtration and random sample-count conditions.

Do not claim validity for arbitrary dependent time series. Use independent blocks or separately prove a martingale/mixing extension.

For J bins and K positive scales, a simple allocation is \(\alpha_{j,a}=\alpha/(JK)\). Weighted allocations are allowed only if fixed before V labels and sum to at most alpha.

---

## 6. Target-mass confidence set and robust LP

### 6.1 Target mass estimation

Use independent unlabeled target covariates \(U_T^{mass}\) of size m. Let N_j be the count in bin j. Construct two-sided Clopper–Pearson intervals:

\[
q_j\in[q_j^L,q_j^U].
\]

For familywise error delta, use tail probability \(\delta/(2J)\) for each side of each marginal interval.

Define:

\[
\mathcal Q=\{q:\sum_jq_j=1,\ q_j^L\leq q_j\leq q_j^U\}.
\]

Then \(P(q^\star\in\mathcal Q)\geq1-\delta\).

### 6.2 Local scale selection

For each active bin:

\[
a_j^\star=\arg\max_{a\in\mathcal A}
\{L_{j,a,n_j}-\kappa_{j,a}\}.
\]

Tie-break toward the smallest scale. Because zero belongs to A and has exact gain zero, an unsupported or unhelpful bin can fall back to F.

For inactive bins set \(a_j^\star=0\). Let:

\[
l_j=L_{j,a_j^\star,n_j}-\kappa_{j,a_j^\star}.
\]

This selection is valid because T4 covers all registered scales simultaneously.

### 6.3 Robust target-mass LP

\[
\boxed{LCB_T=\min_{q\in\mathcal Q}q^\top l.}
\]

This is the LP:

\[
\min_q\sum_jq_jl_j
\quad\text{s.t.}\quad
\sum_jq_j=1,\quad q_j^L\leq q_j\leq q_j^U.
\]

Solve exactly by:
1. initialize q at q^L;
2. compute remaining mass \(r=1-\sum_jq_j^L\);
3. sort bins by increasing l_j;
4. allocate remaining mass to the smallest l_j until upper bounds are reached.

Cross-check against `scipy.optimize.linprog` and brute-force vertices for small J.

### Theorem T5 — SABER target-risk certificate

Under A1–A3 and T1–T4, with the target-mass set built from independent unlabeled target covariates:

\[
P(\Delta_T(\mathbf a^\star)\geq LCB_T)\geq1-(\alpha+\delta).
\]

Therefore:

\[
\boxed{
P(LCB_T>\gamma\text{ and }\Delta_T(\mathbf a^\star)\leq\gamma)
\leq\alpha+\delta.
}
\]

The result remains valid when local scales are selected from V labels because all registered bin/scale confidence sequences are simultaneous.

If L_w is estimated with error \(\delta_w\), total error becomes \(\alpha+\delta+\delta_w\).

### 6.4 Certificate states

- `CERTIFIED_IMPROVEMENT`: LCB_T > gamma.
- `CERTIFIED_NONINFERIOR`: 0 ≤ LCB_T ≤ gamma.
- `NO_UPDATE`: every selected scale is zero.
- `ABSTAIN`: invalid support/ratio assumption, invalid confidence set, non-finite values, or implementation contract failure.

Do not label NO_UPDATE as successful improvement.

### Theorem T6 — LP sharpness over the declared uncertainty set

Given only q∈Q and \(\mu_{T,j}\geq l_j\), the worst-case lower bound on \(\sum_jq_j\mu_{T,j}\) is exactly \(\min_{q\in Q}q^\top l\). Prove by constructing a feasible distribution attaining the LP optimizer and setting each conditional mean to its lower endpoint.

This is sharpness relative to the declared uncertainty set, not a global minimax theorem.

---

## 7. Adaptive label allocation — optional extension

Do not make adaptive allocation a dependency of the first correctness proof. First validate fixed per-bin sample sizes.

Afterward, test a predictable target-weighted allocator:
1. collect a pre-registered pilot m0 in every active bin;
2. compute current robust LP minimizer q*;
3. set priority \(priority_j=q_j^\star B_j/\sqrt{n_j+1}\);
4. request the next source label from the active bin with largest priority;
5. update relevant bin confidence sequences;
6. stop when target LCB crosses gamma or budget is exhausted.

### Theorem T7 — Predictable allocation validity

If each selected bin returns a fresh iid draw from the source distribution conditional on that bin, and the bin choice is measurable with respect to the past filtration, the binwise confidence sequences remain valid at arbitrary stopping times.

This proves validity, not allocation optimality.

For finite offline datasets sampled without replacement, use a finite-population confidence sequence or fixed sample design. Do not apply the iid proof to without-replacement samples.

---

## 8. Additional theory target: two-resource sample-complexity frontier

This is a research target, not an established theorem.

Let n be labeled source validation size, m unlabeled target covariate size, \(s=\Delta_T-\gamma\), \(\sigma_j^2\) conditional variance and q_j target mass.

A candidate upper-bound form is:

\[
s\gtrsim
\sum_jq_j\sigma_j
\sqrt{\frac{\log(1/\alpha)+\log\log n_j}{n_j}}
+r_Q(l,m,\delta)+\sum_jq_j\kappa_j.
\]

Derive \(r_Q\) from the actual target-mass confidence set; do not guess it.

Candidate lower-bound program:
1. labeled-source axis: q known, perturb one conditional bin mean;
2. unlabeled-target axis: conditional means known, perturb target bin mass across bins with different gains;
3. shift-nuisance axis: construct indistinguishable source/target samples with different within-bin ratio oscillations.

If no matching lower bound is proved, present only the upper bound and do not claim minimax optimality.

---

## 9. Complete algorithm

```text
INPUT:
    H, S, U_S_design, U_T_design, U_T_mass, V
    fixed loss, alpha, delta, gamma
    fixed partition, metric, L_w and support thresholds
    fixed scale grid A including 0

1. Fit F on H; freeze and hash.
2. Fit one residual path G using S only and full-learner cross-fitting.
3. Select path length and M_j using S only.
4. Build bins and support gate using registered metadata/unlabeled design data.
5. Estimate target mass confidence set Q from U_T_mass.
6. For each active bin and positive scale:
       compute B_j,a and kappa_j,a;
       update betting lower CS using V rows in that bin.
7. Choose local scale a_j maximizing L_j,a - kappa_j,a.
   Include exact zero fallback; deterministic tie-break.
8. Set l_j = L_j,a_j - kappa_j,a_j.
9. Compute LCB_T = min_{q in Q} q dot l.
10. Return CERTIFIED_IMPROVEMENT / CERTIFIED_NONINFERIOR /
    NO_UPDATE / ABSTAIN.
11. Deploy exactly F plus the selected clipped local residual.
12. Open T only after the predictor and certificate are locked.
```

---

## 10. Mandatory baselines

1. F_frozen.
2. CRB_global_cert.
3. CRB_global_uncert (diagnostic only).
4. S_pointwise (V5 ratio-envelope).
5. SABER_fixed.
6. SABER_local_no_cert (lesion only).
7. LGB_retrain_HS.
8. LGB_recent_only.
9. LGB_recency_weighted.
10. LGB_tuned_HS with fixed tuning budget.
11. ScoreStop/SCST if faithfully implementable.
12. LTT/aLTT if estimand and assumptions match.
13. Weighted LTT for covariate-shift risk control.
14. Oracle-bin diagnostic only in synthetic experiments.

Do not omit recent-only and recency-weighted retraining in temporal experiments.

---

## 11. Experimental waves and gates

### W0 — Prior art, repository and data audit

- Verify current HEAD and clean working tree.
- Read V5 handoff and final results.
- Update novelty matrix with 2026 papers.
- Inspect full methods and appendices of nearest papers.
- Verify data usage and licensing.
- Freeze development/confirmation task lists.

PASS: theorem-level novelty matrix exists; no direct duplicate; data list and protocol hashes frozen.

FAIL: if the main claim is only “e-process plus importance weights”, stop. If an identical binwise local risk certificate exists, redesign before coding.

### W1 — Correctness and theorem smoke tests

Run all A0 tests in the registry. Smoke tests are small and deterministic. Do not start full Monte Carlo before W1 passes.

PASS:
- all mathematical invariants pass;
- no V-label leakage;
- certificate/deployment prediction equality;
- numerical failure modes fail closed.

Any violation of Z≥-1, alpha accounting, support gate or predictor equality is immediate STOP.

### W2 — Synthetic calibration and power

Core design:
- J={2,4,8};
- scales={0,.25,.5,.75,1};
- target mass m={500,2,000,10,000};
- source validation n={500,1,000,2,000,5,000};
- alpha=.025, delta=.025;
- L_w h in {0,.25,.5,1}.

Do not run a dense Cartesian product. Use the registered core matrix.

Nulls:
- no residual gain;
- global zero gain with heterogeneous bins;
- one bin at boundary;
- target-mass uncertainty only;
- exact piecewise-constant ratio.

Alternatives:
- one high-gain target bin;
- positive gain in common bins and zero elsewhere;
- mixed good/bad bins;
- high constant density ratio;
- bounded within-bin ratio variation;
- low/high variance with same mean.

Stress outside theorem:
- ratio oscillation above L_w h;
- concept shift;
- target support absent from source;
- temporal dependence beyond registered block assumption.

PASS:
- one-sided 95% CP upper bound for false certification ≤ alpha+delta+.01;
- target-mass coverage lower bound ≥1-delta-.01;
- simultaneous CS coverage lower bound ≥1-alpha-.01;
- at least 80% power in 3/4 moderate alternatives at n_V=2,000;
- SABER improves power by ≥20 percentage points or reduces median labels-to-certificate by ≥30% versus S_pointwise in registered high-noise J=4 designs;
- no false certificate in exact support-off test.

If weighted LTT already dominates old S, report it. Do not select only favorable comparators.

### W3 — Development tasks

Use eight V5 development tasks only for development:
- moneyball;
- bike_sharing_dc;
- diamonds;
- wind_ireland;
- house_prices_ames;
- employee_salaries;
- qsar_tid_11;
- california_housing.

Replay:
- E3 temporal support mismatch;
- E3b same-window design;
- local patch vs global patch;
- support gate on/off;
- old S pointwise vs SABER;
- recency-weighted retraining;
- target-mass uncertainty and L_w sensitivity.

PASS:
- no harmful patch in registered support-mismatch stress when unsupported bin is disabled;
- positive certified target gain on at least 3/8 tasks;
- better power or label cost than S_pointwise;
- at least one temporal task retains practical advantage over both retrain_HS and recency-weighted retraining.

If no temporal task remains positive after recency-weighted retraining, drop temporal claim.

### W4 — Fresh confirmation

V4 metadata audit lists candidate untouched regression tasks:
- mercedes_benz;
- allstate_claims;
- superconductivity;
- physiochemical_protein;
- backups: grid_stability, cpu_activity.

Before use:
- recheck data usage ledger;
- recheck license and row/feature counts;
- confirm not used in V5 development/tuning;
- freeze hashes before labels are opened.

Also identify at least four untouched temporal/domain pairs using metadata-only search.

Minimum:
- at least 8 independent task/domain pairs;
- at least 4 with pre-registered covariate or temporal shift;
- 10 registered seeds/splits per task where sample size permits;
- task-level, not row-level, inference.

PASS:
- task-level paired 95% CI for target Huber gain over F above zero;
- at least 70% tasks positive;
- one-sided 95% upper bound on harmful certified updates ≤ alpha+delta+.02;
- SABER beats S_pointwise on power or label cost;
- at least one practical comparison beats recency-weighted retraining at matched label budget.

If safety passes but practical utility fails, claim only a safe certification layer—not a better adaptation algorithm.

---

## 12. Metrics and analysis rules

Primary:
- target Huber gain relative to F;
- false-certificate rate and exact one-sided 95% CP interval;
- certification rate;
- labels-to-certificate;
- abstention rate and reason;
- target-mass confidence-set width;
- robust LP lower-bound width;
- source/target support diagnostics.

Secondary:
- RMSE, MAE;
- runtime, peak RAM;
- number of active bins and selected local scales;
- model size and prediction latency;
- retraining compute and update time.

Average seeds within task first. Infer at task/domain level. Do not treat repeated seeds on one dataset as independent tasks. Preserve all failures, OOMs, timeouts and non-finite units. Pre-write analysis code before full results are opened.

---

## 13. Mandatory negative controls

1. No residual: G=0. No improvement certificate.
2. Permutation null: Y independent of X after permutation before fit.
3. Oracle base: F is the true conditional risk minimizer.
4. Concept shift: change P(Y|X). Do not claim covariate-shift theorem applies.
5. Within-bin ratio violation above L_w h. Report failure boundary.
6. Support hole: target mass appears in a region with no source support. Patch must be disabled there.
7. Temporal unseen season: reproduce E3 summer/autumn/winter support mismatch.
8. Validation-label poisoning: mutate y_V; G, partition, M_j and S-only choices do not change.
9. Target-label poisoning: mutate y_T; no predictor, scale, confidence set or certificate changes.
10. Scale-selection multiplicity: select across all registered scales/bins and verify allocated error.

---

## 14. Stop rules

Immediate STOP for the affected track if:
- any V label influences G, path length, partition, clipping caps or scale grid;
- deployed predictor differs from certificate predictor;
- any normalized betting increment is below -1 beyond tolerance;
- target-mass set does not contain empirical mass vector;
- LP differs from brute-force enumeration;
- active bin violates registered support/ratio assumption;
- concept shift is silently treated as covariate shift;
- alpha/delta change after full results are inspected.

Never clip W_max to an arbitrary constant, replace zero support bounds by epsilon, tune L_w on V labels, use T labels to choose bins/scales, turn abstention into PASS, or call reused development tasks fresh confirmation.

---

## 15. Repository constraints

Create all V6 work under `research_v6/`.

Read-only references:
- `research_v5/track_e/frozen_base_crb.py`
- `research_v5/common/eproc.py`
- `research_v5/common/core.py`
- `ecl/evalue.py`
- `ecl/losses.py`
- `ecl/candidates.py`

Do not modify:
- `ecl/`
- `ecl/_reference/`
- `ops/kq.py`
- V5 locks/results
- production defaults

Implement a path-only builder with no validation-label argument. Do not branch-switch, commit, push or alter repository state without explicit owner approval.

---

## 16. Required outputs per job

Each job must produce:
1. `protocol.md`;
2. `protocol.sha256`;
3. `LOCK.json` with code/config/data hashes;
4. append-only raw JSONL;
5. pre-written `analysis.py`;
6. `summary.json` with exact numerator/denominator and confidence intervals;
7. `verdict.json` with PASS/FAIL/INCONCLUSIVE/ABSTAIN;
8. `REPORT.md`;
9. runtime and peak-memory logs;
10. updated claim ledger.

No test may be omitted without a written amendment before results are opened.

---

## 17. Final scientific decision

SABER proceeds to a full paper only if:
- T1–T6 are proved with stated assumptions;
- W1 correctness passes;
- W2 power passes against pointwise S and weighted-LTT baselines;
- W3 shows useful target-risk gain and support protection;
- W4 confirms the effect on untouched task/domain pairs;
- the updated prior-art matrix finds a non-derivable contribution.

The strongest defensible claim is:

> A finite-sample, anytime-valid method for selecting support-localized residual corrections under a structured covariate-shift model, with a target-mass robust lower bound on risk improvement and explicit labeled/unlabeled sample costs.

If the two-resource lower bound is not proved, omit the minimax claim. If practical utility fails, do not claim an adaptation advantage over retraining.

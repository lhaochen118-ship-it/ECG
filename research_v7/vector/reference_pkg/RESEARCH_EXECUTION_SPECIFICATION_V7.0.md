---
title: "ECG V7.0 | VECTOR Research Execution Specification"
subtitle: "Variance-efficient continuous target-risk optimization with transfer certificates"
date: "16 December 2026"
geometry: margin=23mm
fontsize: 11pt
---

# 0. Executive decision and evidence boundary

**Method:** VECTOR (Variance-efficient Continuous Target-risk Optimization with Robust transfer). Name is provisional; check collisions in W0. Repository: [ECG](https://github.com/lhaochen118-ship-it/ECG), audited main SHA `0b3b08f9497a10b89a0f741b75faa31c5f042dcc`, merge PR #8, dated 15 December 2026. Main tree has 1,961 entries, not truncated, no research_v6 directory. This audit re-read the main status, final report, frozen residual learner, e-process implementation, ratio set, loss library, E3b runner and usage ledger, and the saved V6 ZIP. It is a focused audit, not a byte-by-byte review of every raw result or branch. V6 is a proposed specification, not a run. Do not invent V6 results. Reference tests in this package are only mathematical/numeric smoke tests.

**Decision:** keep V5 and SABER as baselines, not as the main research trajectory. Develop a certificate that exploits paired prediction contrasts and shares statistical information across a continuous family of candidate updates. Use exact squared-loss algebra, target feature moments, and a single joint confidence event for a low-rank vector of unknown directional gains. The central research question is whether the geometry of the update family yields substantially more power at the same certified risk and acquisition cost, including under a declared transfer model. Do not claim arbitrary concept-shift safety, or unconditional real-world guarantees.

**Ambition:** NeurIPS-level paper. 90% is the owner's aspirational standard, not a calibrated acceptance probability. Require mathematical validity, novelty relative to optimal linear estimation and safe policy improvement, strong baselines, held-out confirmation, and adversarial reviewer simulation. If the core novelty or utility fails, kill or pivot, not lower the gates after results.

## 0.1 Repository findings and causal diagnosis

| Evidence on V5.1 | Consequence |
|---|---|
| E1 direct null checks 35k reps; E1 end-to-end 1/1000 and 0/1000 false crossing | Existing bounded-loss tests are useful reference controls, not novelty. |
| E2 full 4,500 units; n_update=500 moderate power <=7%; XOR 25% at n=2000 | Need both smarter candidate generation and more efficient testing. |
| E3: bike, 5/5 certified, target relative Huber gain near -1.54 | Validation certification is not target certification; concept change/support mismatch must be explicit. |
| E3b: 240 executed, 80 skipped, median task median gain 0, 3/8 positive | Generic residual booster claim is rejected; 0/66 observed harmful certified units is not universal safety. |
| bike +0.717 vs HS retrain +0.004; wind +0.190 vs +0.142 | Promising dev findings only; add recent-only, recency-weighted and drift-adaptive retraining. |
| P2 50/50 abstain | All-group IUT is an inappropriate bottleneck for global gain; keep protected groups only if explicitly mandated. |
| S2 0/40 robust accept; S1 original noisy design near zero power | Pointwise adverse ratio envelope spends signal on nuisance uncertainty. |
| SABER V6 local bin/scale CS and target-mass LP | Valid conditional on assumptions, but J*K multiplicity and per-bin label fragmentation may remain. |

Code audit findings:
- `research_v5/track_e/frozen_base_crb.py`: fit_frozen takes V and certifies geometric checkpoints. The candidate path chooses block/eta based on pooled OOF labels; individual block fits exclude their held-out rows but global adaptive path selection uses them. OOF curve is a model-selection heuristic, not an independent estimate of the entire selection pipeline. Independent V preserves conditional certificate validity; use nested OOF for candidate performance claims. Never call fit_frozen as a V7 path constructor.
- `ecl/losses.py`: Huber delta from y_S and actual clipping imply a deterministic Lipschitz difference bound; it is often grossly larger than signal. ClippedSquaredLoss clips BOTH outcomes and predictions. Conditional on training-derived fixed clip bounds, its boundedness is valid for the **clipped estimand**; sample quantiles do not prove the raw outcome is bounded. V5 spec forbids using this loss as certification; do not mutate V5. V7 registers a distinct clipped squared estimand, evaluated consistently. Original raw RMSE is secondary only.
- `research_v5/track_s/ratio_set.py`: separately bounded source/target mass intervals and rowwise adverse weights; global W_max explodes if any source-bin lower mass approaches zero. No arbitrary epsilon replacement. VECTOR does not estimate density ratios in its primary structural arm.
- `research_v5/common/eproc.py`: optional-stopping first crossing available; fixed-date V7 theorem is not anytime-valid until a separate spending schedule or CS proof is implemented.
- E3b uses same-window V/T via randomized blocks; cannot claim genuine forecast validity. Dataset seeds/windows may share data, so binomial CP over repeated real splits is not a valid independent-task inferential guarantee.
- Old baseline gaps: ScoreStop/SCST, LTT/aLTT, weighted LTT, recency-aware retrain; V6 package also needs an actual fresh confirmation ledger.

## 0.2 Research paths examined and choice

| ID | Idea | Decision |
|---|---|---|
| A | Empirical Bernstein / smaller Huber caps | Baseline/ablation; does not solve transfer. |
| B | SABER binwise LP, sharp ratio-oscillation TV | Baseline; improve penalty, does not remove fragmentation. |
| C | Continuous shared directional confidence + exact target quadratic | PRIMARY; removes scale-grid search and estimates only the relevant contrast moments. |
| D | Conditional gain smoothness/transport matching | Comparator/extension; strong prior art on partial identification without overlap. |
| E | Prediction-powered contrast with learned control variate | Integrate as frozen pilot outcome model; honest bias allowance mandatory. |
| F | Certified low-dimensional adaptation by model averaging | Integrate candidate convex hull; use strong candidate models not just residual blocks. |
| G | Target-label active audit with zero shift assumption | Separate higher-information baseline; no unfair comparison to no-target-label arm. |
| H | Drift sensitivity budget and rolling re-certification | Optional extension; no unlabeled test can identify arbitrary Y|X change. |
| I | Risk-dependent lower bound for choosing no update | Core theory: design-specific price of weak identification. |
| J | Continuous unbounded squared loss | Optional known sub-Gaussian noise/model bias assumptions; not a primary verified claim. |

# 1. Problem, inputs and estimands

## 1.1 Data contract

H: historical training labels; S: update training/selection labels; A: optional disjoint pilot labeled data (count against update budget); U_design: unlabeled covariates for representation, active-region gate, fixed clip, dictionary design; V: fresh source validation covariates and labels; U: independent iid target covariates; T: independent sealed target evaluation labels. Disjoint rows, subjects, groups and time blocks as applicable. F, candidate functions, m0, feature map phi, scales, radii and gate are frozen BEFORE opening V labels and U. W may depend on X_V and U (never their labels). If T is unavailable, report certification and power simulation, not empirical target gain. If target deployment is a fixed finite batch U, claim conditional batch risk; if population claim, use the U uniform adjustment below. Do not use U_design/U interchangeably. A separate temporal protocol must specify actual inference units and dependence assumptions.

## 1.2 Loss and predictor family

Fix outcome/prediction transform `clip((y-lo)/(hi-lo),0,1)` with lo,hi finite from an externally known range or H/S only (e.g. 0.5th/99.5th H percentiles, padded if constant). Primary Y is transformed label. Base f=clip(F), candidates c_k=clip(C_k), k=1..K. Gate g_k(x) in [0,1], fixed on design data; replace c_k by f+g_k(c_k-f). Define d_k=c_k-f; stack d(x) in R^K, |d_k|<=1. Feasible coefficients:

$$
\mathcal A=\{a\in\mathbb R^K:a\ge0,\;\mathbf 1^Ta\le1\},\qquad f_a(x)=f(x)+d(x)^Ta.
$$

This is a convex combination of frozen f and candidate predictors on the original full feature space. All predictions are in [0,1]. a=0 is the **exact** fallback. No refit after certification. Loss is squared error on the transformed scale. If outcomes known bounded, this equals raw MSE up to a fixed scale. Otherwise do not call it raw MSE. Huber-based V5 comparison uses separate clearly labeled metric and re-certifies on the same loss when comparing power.

For finite target covariates t_j, define Q=m^{-1} D_T^T D_T, b=m^{-1} D_T^T (m_T(T)-f(T)), where m_T=E[Y|X] and D_T has rows d(t_j)^T. Exact conditional batch improvement:

$$
\Delta_U(a)=2a^Tb-a^TQa.
$$

Population improvement is analogous with expectations under P_T. The loss difference is bounded in [-1,1]. Primary test margin gamma=0; numerical deploy tolerance 1e-8 on normalized loss, and predeclared practical threshold separately.

# 2. Structural transfer model and limits

## 2.1 Primary sensitivity model

Choose m0(x) in [0,1] and phi(x) in R^r, norm <=1 (e.g. standardized random Fourier features, spline basis, frozen encoder features, or compact residual basis) from H/S/A/U_design ONLY. On validation and target support suppose there exists the SAME theta, norm <=R, such that

$$
m_S(x)-m_0(x)=\phi(x)^T\theta+e_S(x),\quad |e_S(x)|\le\epsilon_S,
$$

$$
m_T(x)-m_0(x)=\phi(x)^T\theta+e_T(x),\quad |e_T(x)|\le\epsilon_T.
$$

For source shared structural relation with misspecification epsilon_S, a target conditional-mean drift bound rho implies epsilon_T=epsilon_S+rho where the source structural relation extends to target support. More general separately justified epsilon_T allowed. This is NOT a distribution-free assumption and not automatically true under covariate shift. It is stronger than mere equality of conditional outcomes on overlapping x. It permits certain structural extrapolations with no density-ratio upper bound. If no external/known model supports R, epsilon_S, epsilon_T, report sensitivity curves and **ASSUMPTION_CONDITIONAL**, not unconditional real-data certificates. Simulation known model uses oracle-valid bounds; semi-synthetic conditional m constructed and fixed; real data honest status.

Conditional on X_V, U and frozen design, labels Y_i independent, noise xi_i=Y_i-m_S(x_i) has mean zero and sigma-sub-Gaussian mgf. Bounded labels imply sigma=1/2 by Hoeffding lemma. No independent noise assumption for repeated time series observations; group/block-level extension must be proven separately. r=0 is allowed (constant empty structural class). No distribution matching from unlabeled covariates can certify arbitrary response drift.

## 2.2 Assumption audit and deploy status

1. KNOWN_VALID: synthetic ground truth, designed randomized source/target sampling with known weights for alternate arm, or external scientific bounds.
2. DECLARED_SENSITIVITY: structural radius/misspecification assumption not empirically proven; report entire curve R in {0.5,1,2,4}, epsilon_S in {0,.01,.025,.05,.10}, added drift rho in {0,.01,.025,.05,.10}; normalized range. These are sensitivity values, not chosen headline guarantees.
3. INVALID/UNKNOWN: fail closed or show research-only scenario estimates. Finite calibration diagnostics may falsify a class but cannot prove a uniform bound outside support.
4. Actual target labels, if available, support separate direct paired certificate; no transfer model required under iid labeled target sampling.

## 2.3 Sharp shift penalty comparator (SABER+)

If conditional source-to-target ratio r(x) has max/min <= kappa (>=1) within a bin, normalized density ratio has mean 1. Max TV is (sqrt(kappa)-1)/(sqrt(kappa)+1): bound a two-point ratio at its extremes, optimize over lower endpoint a in [1/kappa,1], attaining a=1/sqrt(kappa). Then for D in [-B,B], |E_T D-E_S D|<=2B TV. Compared with V6 Gruss B(kappa-1)/2 this is no larger (and stays <=2B). Implement as baseline, not main novelty. Requires ratio assumption; ignores concept drift.

# 3. VECTOR core certificate

## 3.1 Construct the directional estimator (fixed design)

Let n=|V|, m=|U|, Phi in R^{n x r}, Phi_T in R^{m x r}, D in R^{m x K}. Derive

$$
C=D^T\Phi_T/m,\qquad b_0=D^T(m_0(T)-f(T))/m.
$$

Choose weight matrix W in R^{n x K}, from X_V, U and frozen design only. Standard reference:

$$
W=\Phi(\Phi^T\Phi+\lambda I)^{-1}C^T,\qquad\lambda>0.
$$

Scaling: lambda = n * lambda0, lambda0 in {1e-4,1e-3,1e-2,1e-1}; choose lambda0 using S-only or feature-only objective PRIOR to V labels. Solve linear systems, never explicit inverse. Optional better W minimizes geometric uncertainty (section 5). Define

$$
\hat b=b_0+W^T(Y_V-m_0(V)),\quad M=C^T-\Phi^TW.
$$

M shape (r,K). With `w(a)=Wa`:

$$
\beta(a)=R\|Ma\|_2+\epsilon_S\|Wa\|_1+
\epsilon_T\|Da\|_1/m+c_\alpha\|Wa\|_2.
$$

Three deterministic bias terms and one stochastic term. W encodes which source labels identify the target patch; cancellation between positive/negative candidate corrections is retained. Unlike absolute importance ratios, W may be signed. Do not normalize each weight independently; negative weights are necessary for directional moments.

## 3.2 Simultaneous stochastic ball

Let k=rank(W). For theorem-safe implementation, upper bound k by min(n,K), or min(n,r,K) for ridge W=Phi A (exact algebraic structure), unless a sharper exact rank is known; never numerically underestimate rank. Let U_W be an orthonormal basis for the column space of W. Use

$$
c_\alpha=2\sigma\sqrt{\log(1/\alpha)+\tfrac{k}{2}\log2}.
$$

With probability >=1-alpha *conditional on features*, all a satisfy

$$
|a^TW^T\xi|\le c_\alpha\|Wa\|_2.
$$

Proof: conditional independent sub-Gaussian coordinates imply v^T xi sub-Gaussian sigma||v||. For standard normal Z in R^k independent, integrate E exp(Z^T U_W^T xi/(sqrt(2) sigma)) over Z; obtain E exp(||U_W^T xi||^2/(4 sigma^2))<=E exp(||Z||^2/4)=2^{k/2}. Markov and Cauchy-Schwarz yield the result. For W=0 stochastic term 0. May use sharper mgf optimization or deterministic finite-net comparator only after locking proof; no unproven variance estimate.

## 3.3 Continuous lower bound and decision

$$
\mathcal L_U(a)=2a^T\hat b-a^TQa-2\beta(a).
$$

This is concave on the simplex (Q PSD, norms convex). Solve the convex minimization of -L using SOCP/CVXPY in full implementation. Reference SLSQP only proposes a feasible candidate; correctness does not require optimality: recompute objective from projected coefficients, using shared predictor, and verify finite, feasible and positive. Never trust a solver flag or report its unconstrained objective as certificate. Objective includes a=0 with L=0. Return fallback F if L<=gamma+numeric tolerance. If positive return candidate with certificate status conditional to declared assumptions. Report each penalty, rank, effective weight concentration ||Wa||2, condition number, candidate diversity. For deployment, coefficients and gate serialized and hashed.

## 3.4 Target population adjustment

Conditional-batch claim is useful for a fixed deployment pool. For population claim, assume U iid from target and candidate dictionary and m0/phi frozen independently of U. Each b_k integrand d_k(m_T-f) lies [-1,1], each Q_kl integrand d_k d_l in [-1,1]. With probability >=1-delta over U (two-sided Hoeffding + union):

$$
t_b=\sqrt{2\log(4K/\delta)/m},\quad
t_Q=\sqrt{2\log(4K^2/\delta)/m}.
$$

For every a (including label-selected a), |Delta_T(a)-Delta_U(a)|<=r_U(a)=2t_b||a||_1+t_Q||a||_1^2. Use L_T=L_U-r_U; error <=alpha+delta. Set alpha=.04, delta=.01 for population; alpha=.05 for fixed U. This simple bound may be loose; optional sharper uniform matrix bound or independent population audit arm must be proved and separately gated. Report both estimands, never confuse. For U-dependent candidate dictionary, population theorem is invalid; use U_design independently or a fresh audit with fixed selected a.

## 3.5 Optional exact known-ratio comparator

Under known bounded density ratio w=dP_T^X/dP_S^X and common Y|X, estimate b from iid V via w d(V)(Y-f(V)). Freeze dictionary; use simultaneous two-sided Hoeffding on K directional means with range 2 W_max, plus target U for Q. Maximizing continuous quadratic with l1 penalty gives valid population certificate without structural residual assumptions. Use target-labeled direct contrast (w=1, full target validation, no U required) only as separate information setting. Compare to weighted LTT on identical bounded loss/alpha, same target label availability. Estimated plug-in density ratios are diagnostic only unless a valid uncertainty set is supplied.

# 4. Theorem register (proofs, checks, boundaries)

**T1 Exact contrast**: Expand (Y-f)^2-(Y-f-d^Ta)^2=2d^Ta(Y-f)-(d^Ta)^2. Conditional expectation yields Q,b. Prove Q PSD and mixture range for all a. Status: derivation supplied; algebra tests mandatory.

**T2 Structural bias**: b=b0+C theta+D^Te_T/m. E[hat b|features]=b0+W^TPhi theta+W^Te_S. Subtract and use duality (l2 radius, l_inf residuals). The sum of three bias terms is exactly the support function for the relaxed independent balls; it need not be sharp if residuals at identical covariates must agree or bounded means restrict theta. Prove equality constructively in the relaxed class; state non-sharpness otherwise.

**T3 Uniform noise lemma**: Gaussian integration argument in 3.2. Prove conditional mgf, orthonormal basis existence, rank bound, Markov. Handles any adaptive continuous a AFTER V labels, W fixed before labels. Cannot choose W using V labels without simultaneous construction or fresh labels. If choosing several W after validation, allocate alpha across all W (or independent pilot). Scope fixed-time only.

**T4 Batch safety**: Combining T2-T3 gives |a^T(hat b-b)|<=beta(a) simultaneously. Then L_U(a)<=Delta_U(a) for all a. Conditional on features, P(any deployment with Delta_U<=gamma and L_U>gamma)<=alpha. No factor K for scale grid; rank cost remains. Include a=0 fallback and exact deployed predictor identity.

**T5 Population safety**: Prove independent target batch uniform concentration in 3.4, union with T4 conditional event, valid even though W depends on U. Total error <=alpha+delta. Cannot certify actual realized finite T loss from expected-risk theorem; evaluate separately. If adaptive repeated deployments, error budget across rounds or separately proved confidence sequence.

**T6 Oracle certificate regret**: On joint event, |Delta_U(a)-(2a^That b-a^TQa)|<=2beta(a). For a_U*=argmax Delta_U(a), exact maximizing a_hat of L_U satisfies Delta_U(a_hat)>=Delta_U(a_U*)-4beta(a_U*). With optimization gap eta and fallback tolerance gamma >=0, subtract eta+gamma (if fallback, still Lmax<=gamma+eta). For population version subtract an additional 2r_U(a*) and compare to population oracle. This bound quantifies the *utility cost of uncertainty*, not superiority to arbitrary retraining.

**T7 Geometry and no-overlap identification**: For epsilon=0, noiseless V, b determined by theta modulo ker(Phi). All directions a with C^Ta in range(Phi^T) are identifiable even if target support does not overlap. If v in ker(Phi), norm<=R, two models theta=+v and -v generate identical source conditional means; target directional moments differ by 2a^TCv. Require valid bounded means in construction (choose m0=.5, small v, ||phi||<=1); then no honest bound can arbitrarily shrink for unidentifiable directions. With noise, construct Bernoulli outcomes means .5 +/- t phi^Tv (bounded [1/4,3/4]); KL <= constant *t^2 ||Phi v||^2. Le Cam: if Delta under two models straddles gamma and KL small, power bounded by alpha+sqrt(KL/2). Derive explicit constants and optimize v. Critical research deliverable: identify the regime where this lower bound matches upper directional uncertainty (up to rank/log factors). No general minimax claim until proof.

**T8 Weight optimization**: For fixed direction a, minimize R||C^Ta-Phi^T w||2+epsilon_S||w||1+c||w||2 plus fixed target term over w. Convex conic program. Show this is the tightest value *within this chosen bias-plus-noise bound and class of linear estimators* for that direction. If choosing w based on label-selected a, uniform noise requires all w in a predeclared source subspace, not arbitrary R^n; optional W construction predeclares subspace span and uses full rank for c. T8 is not claimed globally minimax. Full matrix W may minimize max coordinate penalty on feature-only designs (section 5). Compare to optimal balancing and AML.

**T9 Sharp SABER ratio penalty**: Prove TV bound above via convex chord on |r-1|, use two-point construction. Confirm equality numerically. Not sole novelty; known bounded likelihood-ratio inequalities must be cited.

**T10 Impossibility under unknown concept shift**: With identical source labels and identical target X, target conditional mean may be zero vs one on a positive-mass region where a changes predictions; construct base f=.5, patch to .5+s, target gain +/-s-s^2. Identical observed law but opposite gain. Any uniformly valid certificate has power <=alpha in the beneficial model. Thus unlabeled drift detectors cannot establish safe future updates without assumptions/target labels.

**T11 Optional time extension**: Pre-register checkpoints n_l=2^l, spend alpha_l=alpha*6/(pi^2(l+1)^2) for l starting 0; repeat conditional fixed-time construction using prefix features and fixed dictionary. Union bound gives familywise across scheduled checkpoints. Fixed U population event reused with one delta. Any other adaptive V stopping requires a proof. For drift across deployments, use separate error budget and actual assumptions.

**T12 Paper-level ambition (open)**: Establish comparison to discrete per-bin/per-scale certificate and weighted LTT: construct a class of low-rank shared conditional means/high J where directional bound scales with rank and informative sample geometry, not per-bin counts. Construct counterexample when bin method is better (misspecification, high r). Show explicit parameter rates and a statistically meaningful lower bound on sample complexity in aligned vs nonaligned directions. W0 prior-art audit must distinguish this from standard optimal linear functional inference, safe policy improvement and quadratic ensemble methods. If T12 merely restates earlier work, redesign or narrow paper; no claim of novel minimax theorem.

**T13 Closed-form optimal ray and continuous selection (prove fully).** For any v>=0 with sum(v)=1, a=t v, t in [0,1]. All four beta terms are positively homogeneous. For fixed U, define s(v)=v^T hat b-beta(v), q(v)=v^TQv>=0. Population mode subtract t_b from s and add t_Q to q. The lower bound is 2t s(v)-t^2 q(v). If q>0, optimum t=clip(s/q,0,1); if q=0, t=1 for s>0 and zero otherwise. Thus a nonzero strict-improvement certificate exists exactly when max over simplex directions s(v)>0 (gamma=0, exact arithmetic). Solve the concave directional objective first as diagnostic; then optimize full quadratic or use ray solution. This decomposes identification from correction size and avoids a separate multiplicity correction for each shrinkage scale. For gamma>0 compare actual max bound, not just s>0. Numerical and practical thresholds still apply.

**T14 Design-aligned rate.** With ridge weights, Phi^T Phi >= n l_min I, lambda=n lambda0, eps_S=eps_T=0, prove ||Wa||2 <= ||C^Ta||2/sqrt(n l_min) and ||Ma||2 <= lambda0/(l_min+lambda0)||C^Ta||2 by diagonalization. Rank(W)<=min(n,r,K) algebraically for this ridge construction (safe rank bound, including r=0). Consequently beta(a) <= ||C^Ta||2 [R lambda0/(l_min+lambda0)+c_alpha/sqrt(n l_min)]. Under well-conditioned low-rank structure, error depends on feature alignment and r rather than J*K independently certified local tests. In ill-conditioned directions or nonzero misspecification, the bound can fail to shrink. Derive extension with singular values and contrast-aligned subspace; compare to known optimal linear inference.

**T15 Restricted-class sample-efficiency separation.** This is an explicit mathematical target, not a universal dominance claim. Fix dictionary and no informative training labels. J equal-mass bins and n/J independent source labels per bin, common mean Y~Bernoulli(.5+h), h in (0,.25], base .5, fixed candidate .5+h, zero fallback; X identifies bin, and target has same uniform bin masses. On null Y~Bernoulli(.5), any nonzero positive patch reduces expected quality. A local method that certifies each bin using only its n/J labels at level alpha/J has P_h(active bin)<=alpha/J+sqrt(2(n/J)h^2), since KL(Ber(.5+h)||Ber(.5))<=4h^2 and Pinsker. Expected active target mass is bounded by that same expression. To patch at least p fraction in expectation, n >= J(p-alpha/J)^2/(2h^2). Under the same shared-intercept model, pooling all n yields a lower mean bound mean(Y)-t, t=sqrt(log(2/alpha)/(2n)); with probability >=1-alpha/2, its error below true mean is at most 2t. For t<h/4, fixed full patch gain lower bound 2h(mean(Y)-t-.5)-h^2>0, hence all bins deploy on that event. n>8 log(2/alpha)/h^2 suffices. This demonstrates linear-in-J separation in label cost for *individual local certification with no cross-bin pooling*, not for the strongest global bin-weighted method, nor when common-mean assumption is false. Note candidate .5+h fixed using a known public effect-size grid independent of validation; compare null with same candidate and no side information about truth. Prove constants and matching single-direction lower bound; experimentally include pooled global/SABER alternative to isolate the source of benefit. This is a sanity contribution and may already be known; T12 still needs a substantive novelty check.

# 5. Learning and optimization design

## 5.1 Candidate dictionary (K <= 12 primary)

Fit frozen historical LightGBM on H (same H and preprocessing across arms). S-only:
1. CONST and affine output calibration.
2. Ridge regression of residual on standardized numeric/categorical features; fixed lambda grid chosen by nested OOF on S.
3. Shallow GBDT residual (depth 2/4, 50/100 trees).
4. V5 path-only candidate (no V labels), nested OOF risk or fixed path length from S.
5. Recent-only LightGBM on S.
6. Recency-weighted H+S LightGBM on predeclared half-life {0.25,0.5,1} times S time span, S-only inner tuning.
7. H+S retrain candidate (optional; distinguish full retrain permitted from patch-only). Record training cost.
8. Optional interaction candidate: random feature ridge with products selected via S-only screening (max 128, no top-6-only restriction).
9. Optional domain-specific offset model (fixed domain schema, not target labels).

Deduplicate candidate predictions by correlation >.999 on U_design; deterministic order preserves earliest. If >12 retain best S-only pre-registered OOF performance with diversity. Do NOT choose dictionary on V labels. Select radius and gate via predeclared independent design. Gates: use distance to nearest training/validation-design support or low leverage on fixed phi, threshold H/S or U_design; do not interpret as a proof of model validity. Include ungated vs gated ablation; outside gate candidate equals f. Candidate improvements may be positive in some bins, negative in others; only global risk is claimed.

## 5.2 Outcome model and features

m0: historical model or independent S-only supervised conditional outcome model, clip to [0,1]. If m0=f, model m_S-f is residual. Feature maps fixed in S/design: (A) r<=16 spline/linear; (B) r<=32 random Fourier features with fixed seed and bandwidth median distance on S; (C) r<=64 candidate residual columns; (D) oracle linear for simulation. Normalize by a fixed global feature norm bound from construction (radial clipping); no sample maximum pretending to bound arbitrary test feature. Intercept included then normalized. Compare with S-only m0=0.5, and no augmentation. R and eps are not fit on V. Use known valid radii in generative tests; no hindsight calibration using T.

## 5.3 W variants and optimization

Reference ridge W as section 3.1. Feature-only optimization alternative: each column k solves min_w R||C_k-Phi^T w||2 + epsilon_S||w||1 + c_K||w||2, where c_K uses rank upper K. Joint W may optimize max across registered candidate directions plus Frobenius regularization. Freeze W before V labels; choose variant fixed by W0 or feature-only criterion. For real sensitivity grid W can depend on radius; if selecting a radius/variant after V and calling it certified, Bonferroni across variants or new audit. Sensitivity curves are descriptive conditional on each assumption, not a simultaneous choice of plausible assumption. For fair comparison test fixed W and tuned W with same computational caps.

## 5.4 Large n,m and numerical scaling

Compute D_T^T Phi_T and Q in chunks, no n*m distance matrix. O(n r^2 + mKr + r^3 + n r K + mK^2) with ridge; memory O(nr+nK+mK) or streaming moments where possible. SOCP uses nK memory; use ridge default for CPU. For source bias/norm compute Wa directly; for stochastic term can precompute W^T W but ensure PSD and conservative roundoff. Use float64. Fail closed on NaN/Inf, bad dimensions, invalid probability/range/negative gamma, unknown model assumptions, PSD issues beyond numerical tolerance. Cholesky/lstsq guarded; no silent jitter change of objective. Solver candidate projection verified; numerical tolerance scaled explicitly. Optimize normalized risk; report raw RMSE/MAE separately and inference latency.

# 6. Exact pseudocode and API

```text
fit_design(H,S,A,U_design,config):
    freeze transform from H/S and hash F
    fit F; fit candidate family, m0 and phi using H/S/A only
    learn fixed gates, cap K, r, freeze all choices
    return FrozenDesign (no V or U labels in API)

prepare_certificate(design, X_V, U, config):
    check split IDs, transform, shapes, assumption status
    fT, DT, phiT, m0T = design.evaluate(U)
    phiV, m0V = design.evaluate_source(X_V)
    Q = DT.T @ DT / m
    C = DT.T @ phiT / m
    b0 = DT.T @ (m0T - fT) / m
    W = solve_feature_only_weights(phiV, C, frozen_config)
    M = C.T - phiV.T @ W
    c = 2*sigma*sqrt(log(1/alpha)+K_rank_upper*log(2)/2)
    lock design / feature matrices / W / config / sample IDs
    return PreparedCertificate

certify(prepared, yV):
    assert hash and transformed yV in [0,1]
    b_hat = b0 + W.T @ (yV-m0V)
    define beta(a) using M, W, DT, radii and c
    L(a) = 2*a @ b_hat - a @ Q @ a - 2*beta(a)
    if population: L(a) -= 2*t_b*norm1(a)+t_Q*norm1(a)^2
    a_proposal = solve_concave_max(L, simplex_with_zero)
    a = explicitly_project_and_verify(a_proposal)
    recompute bound and predictor; no labels used after this
    if invalid/unknown assumption or L(a)<=gamma+tol: return F
    else freeze a and return certified conditional predictor

evaluate_sealed_T(frozen_policy, target_labels):
    assert decision artifact and data hashes fixed
    report realized paired primary gain, raw secondary metrics
    never modify certified policy or rerun selection with T labels
```

Public API: `prepare(design, X_V, U, config)`, `certify(prepared, y_V)`, `predict(X)`; `evaluate` must be in separate experiment module. No target labels accepted by any other API. Source labels used ONLY in b_hat, not W, M, Q, radii or dictionary. Weights/candidates built once; a chosen after labels is permitted by T4.

# 7. Module and migration contract

```text
research_v7/
  protocols/{config.json,data_ledger.json,locks/}
  core/{contrast.py,features.py,weights.py,noise_ball.py,
        bias.py,certificate.py,optimizer.py,population.py}
  candidates/{frozen_design.py,library.py,gate.py,nested_oof.py}
  baselines/{v5_adapter.py,saber6.py,saber_sharp.py,ltt.py,
             weighted_ltt.py,balancing.py,recency.py,direct.py}
  experiments/{dgp.py,run.py,analysis.py,registry.json}
  tests/{test_identity.py,test_bias.py,test_uniform.py,
         test_solver.py,test_leakage.py,test_shift.py}
  reports/{claims.json,prior_art.md,theorems.md,results/}
```

Protected paths: ecl/, ecl/_reference/, ops/kq.py, existing V1-V5 raw/locks and production defaults. Do not overwrite historical files. Use read-only references to V5 Huber, candidate library, base adapter, split and hash functions. Work under research_v7 only; no push without explicit owner approval. Do not enable kq loop. Reference file in ZIP is isolated numerical core, not full ECG integration.

# 8. Wave program and exact experiments

General: smoke before screening before full. Do not automatically chain full after screening. Freeze analysis script and global config beforehand. All null Monte Carlo reps independent by generating entire data (including H/S/design or explicitly condition on them). Report k/n, CP one-sided 95% upper for independent null reps, power lower confidence bound, abstention and false cert UNCONDITIONAL over all reps; distinguish harm fraction among certified. Never use CP over overlapping real splits as if independent. Repeat seeds within task are averaged first.

## W0: prior art and theory feasibility

- Audit full text of Armstrong/Kolesar optimal inference, Hirshberg/Wager AML, Kallus balancing, Khan/Saveski/Ugander smoothness no-overlap, safe policy improvement and model averaging under shift, weighted/aLTT, confidence intervals under fixed design, SCORESTOP. See prior-art matrix.
- Prove T1-T6, T10 rigorously; map T7/T8/T12 novelty against theorem-level nearest papers; complete paper-level kill audit before large runs.
- Re-audit data usage, licenses, sources, target conditions, task IDs. No use of W4 labels for screening/choice.
- PASS: proof reviewed including all conditioning; no direct duplicate for proposed specific geometry/regret/learning contribution; freeze DGP and test registry. FAIL/REDESIGN if no distinctive mechanism or only combines established linear inference + model averaging. A literature abstract search is not PASS.

## W1: correctness and smoke tests

All A tests in registry. Test formula exactness, simplex, structural bias domination, uniform ball, numerical conditioning, feature-only W invariance, no target leakage, exact fallback, population adjustment, optional spending, concept-shift impossibility. Rank must not be underestimated. Full synthetic replication starts only after deterministic tests pass and proofs accepted. Immediate STOP on false validity claim or deploy mismatch.

## W2: known-law synthetic benchmark

Primary generator (fixed before results):
- X uniform in d=6 features, independent; source first coordinate triangular density or tilted discrete bins. Target shifts: no shift; source x1 in [0,.6] / target x1 in [.4,1]; source mean tilt via rejection weights in [1,5]; target support hole source x1<.4 / target x1>.6.
- phi=[1, scaled x, sin(pi*x1), x2*x3] truncated r={4,8}. Norm capped analytically. m0=.5 plus fixed weak baseline, ensure m=m0+phi theta+e in [0.15,.85]; if not, rescale parameters before generating, log true effective radius. Y Bernoulli(m) for noise stress; low variance arm Y=m+Uniform(-.05,.05) within [0,1]. No post-hoc clipping changes m. theta signal magnitude controls margin; choose via oracle expected gain BEFORE running random reps, using deterministic integration grid/million fixed unlabeled synthetic draws.
- Dictionary include oracle-aligned d, weak d, wrong-sign d, correlated candidates, sparse XOR candidate, and nonaligned d; all range bounded by f. Main synthetic certificates freeze dictionary (isolates inference), secondary full end-to-end fits H/S/V. Generate candidate patches not using T labels. 
- n_V={100,250,500,1000,2000}, m={500,2000,10000}; K={2,4,8,12}; r={4,8,16,32}. DGP matrix in registry design fields, not full Cartesian. Main moderate objective absolute optimal improvement >=.02 normalized squared loss in aligned settings; weak=.002, null optimal gain=0. For null enforce m=f and all nonzero corrections harmful; mixed fixed harmful candidate controls; boundary m=f+d/2 for one fixed candidate (zero gain), note other continuous scales can be beneficial, so test selected policy's true gain rather than label whole instance null.
- Oracle Delta_U computed exactly from conditional mean at U, not noisy T labels. Population truth numerical integration error <=1e-5 via known closed-form or independent rigorous numerical bound; use batch oracle for headline calibration.
- epsilon true={0,.01,.05}, declared >=truth in in-scope cells; violations intentionally underdeclare and label stress outside theorem. R >= true norm; explicit no-overlap nonidentified direction construction. Do not promise rejection of concept shift without target labels.
- Key gates: independent 5,000 rep/null design, CP upper <=.06 for alpha=.05; power at least .8 in >=3 of 4 predeclared moderate designs at n_V<=500, m=2000 (hard gate, no changing); against V5/SABER repaired and strongest valid baseline, >=20 percentage points improvement vs SABER or >=30% reduction in capped labels, and >=10 pp or >=20% reduction against strongest valid comparator in >=2 moderate regimes. Also report weaker/no-shift cases. Gates apply at same estimand, loss, risk level and information. If the moderate n requirement impossible due to lower bound, FAIL rather than redefine moderate. Pass of theorem calibration alone insufficient.

## W3: mechanism and development real data

Eight known V5 dev tasks only: bike_sharing_dc, wind_ireland, moneyball, diamonds, house_prices_ames, employee_salaries, qsar_tid_11, california_housing. Replay E3 chronological and E3b same-window separately. Retain time features if genuinely available at deployment; report legacy loader ablation (bike year removed in V5). Use label budgets {100,250,500,1000,2000} total S+A+V, split 60/40 S(+A)/V, target U independent. Also report n_V alone for sample-complexity comparisons. Small tasks use budget capped by pool, predeclared full pool. No random splitting of causally later labels into S. H/T sizes fixed per task from locked data manifest. Ten paired seeds; real chronological windows nonoverlap where possible. Distinguish configured sensitivity from guarantee.
- Experiment A: representation alignment, residual oracle diagnostics, true/noisy empirical gains, bias vs stochastic decomposition. If failure due to m0 mismatch, improve only on dev and then freeze new protocol.
- Experiment B: real semi-synthetic shift via randomized selection on X with known ratio; intact response law, known-ratio control. Do not manufacture structural truth; exact structural arm uses generated Y with known mean over real X.
- Experiment C: native dataset transfer with sensitivity curves; report R/epsilon break-even, never cherry-pick small values or label them verified.
- Experiment D: under common outcome metric equal total labels; strong recent-only/recency retrain, TabPFN for eligible size (fixed version), CatBoost, XGBoost, LightGBM H+S; source/target importance weighting and kernel balancing, matched nearest neighbor, frozen convex stacking, V5 global certified, SABER V6 repaired, SABER-sharp, weighted LTT, direct labeled target oracle separate.
- Gate A: known-law semi-synthetic in-scope safety passes and moderate utility >=3/4 shift types; no silent out-of-scope certs.
- Gate B: native real (sensitivity status) median realized absolute normalized loss gain >0 and at least 5/8 task medians positive at matched budget; no median task harm >.005; at least 2/8 beat best strong retrain by >.001 absolute mean paired loss OR reduce update computation >=2x at no more than .001 worse. Require meaningful certificate acceptance >=25% in predeclared moderate known-law cells; no safety-by-abstention. If native structural guarantees cannot be grounded, narrow claim to sensitivity analysis or pivot to known-ratio/direct arm.
- Gate C: no temporal forecast claim unless chronological, disjoint source/target regimes with credible drift bound and beat recent-only plus recency-weighted baseline.

## W4: untouched confirmation and paper readiness

Metadata candidates (not asserted fresh): V4 list mercedes_benz, allstate_claims, superconductivity, physiochemical_protein, grid_stability, cpu_activity; consider WILDS domain benchmarks, UCI ElectricityLoadDiagrams or other temporal regression, subject to fresh usage/license and feasibility. Select task list by metadata and frozen sampling protocol prior to any labels; avoid related variants being counted as independent. Minimum 12 independent dataset/domain families, >=4 real shift/time families, 10 locked splits per eligible task. If 12 cannot be verified, pause for owner approval, no substitute after opening results. Benchmark raw and clipped losses separately. A/B structural known-law and native sensitivity are separate cohorts.

- Confirmed primary endpoint: paired normalized squared-loss gain over strongest preregistered certified comparator at same information budget; aggregate within dataset; paired sign permutation/bootstrap at dataset level with 95% CI, report exact sign counts. Use prespecified strongest comparator chosen on W3, other baselines supplementary. Gate: CI lower >0, >=75% (9/12) positive task-family medians, no >.005 median harm vs F, certificate coverage >=25% on known-law moderate cohort, compared at equal alpha. Practical criterion >=20% fewer labels or >=10 pp certification gain versus strongest valid comparator in at least half known-law task families, or >=2x update runtime improvement versus strong retrain with quality noninferiority margin .001 (predeclare which endpoint in W0; no switching after W4).
- Real safety: repeated split harm reporting descriptive; infer at task level (no seed pseudoreplication), no claim 95% per-update future safety solely from observed counts. Formal coverage given assumptions from T4/T5.
- Novelty gate: T12 or equivalent genuine result that is not direct prior-art restatement, rigorous proof, proof audit and two strong independent-by-task replications across configurations.
- Reproducibility gate: deterministic seed manifest, all raw failures, artifact hash, environment lock, reproduction script, compute ledger. Paper claims, limitation statement and registered primary endpoint matched. If any gate fails: NO_GO or narrowed claim, not "90%" assertion.

# 9. Baseline, ablation and measurement contract

Mandatory baseline table must specify information assumptions (oracle w, estimated w, structural R/eps, target labels), loss, n_update, n_V, m, train/cert time, hardware, abstention. For Huber comparisons reproduce V5 unchanged; for power fairness implement same clipped squared contrast in V5-style scalar betting and SABER, or clearly mark inability. Clipped difference absolute bound <=1; local bound 2|d| valid. Weighted known-ratio LTT, simultaneous candidate LTT with Bonferroni, fixed candidate scalar EB/HOEFF, optimal balancing/AML using same phi assumptions, unconstrained non-certified stacking, recency baselines, oracle mixture, no-update. Do not compare oracle assumptions to estimated unknown assumptions as if equal. All baselines use identical H/S/A/V/U/T splits. Retraining may use V labels if budget matches, but cannot claim certified unless separate audit; report both label-matched and fit-only comparisons.

Ablations:
- 1 versus K candidate dictionary; discrete scale vs continuous simplex.
- W ridge vs coordinate SOCP vs direct target validation vs oracle weighted.
- m0=f vs m0=.5; structural radius terms separately; R, eps, rho sensitivity.
- Exact target quadratic vs estimate curvature from labeled V.
- Shared vector noise bound vs coordinate Bonferroni vs binwise CS.
- Gate on/off, candidate interaction on/off, feature-map alignment.
- Rank K vs true rank (only if exactly known), target sample m, label sample n, transfer mismatch.
- Population vs batch certificate; scheduled looks vs fixed time.
- Recent-only, recency-weighted, stronger F and more diverse candidates.

Primary statistical metrics: false certification under true nonpositive Delta, joint coverage over continuous directions (oracle optimizer or numerical grid plus theorem), certified gain, certificate rate, capped label cost (non-cert cost=budget), regret vs oracle mixture, lower-bound width, positive predictor update fraction, bias/noise penalties, failures. Secondary: RMSE, MAE, raw MSE, wall, peak RSS, training/inference time, model bytes, total source records screened (active sampling). CIs paired by independent reps, task families; no reuse of W4 for tuning.

# 10. Agent execution rules and compute

CPU-first. Reference ridge O(nr^2) cheap; synthetic W2 vectorize independent small designs, run 100 smoke then 500 screening then 5000 null/2000 alt full per registered cell, cache fixed covariate designs only if declaring conditional repeated trials. Run W1 deterministically on local CPU. Set OMP/BLAS threads=1 per worker; begin 4 workers, measure actual runtime on smoke; no GPU required except optional heavier candidate model arms. If 5,000 reps per cell cannot finish, report INCOMPLETE and do not count screening as full. Do not launch all waves blindly or allocate GPU before gate. Job outputs: protocol.md, config.json, manifest SHA256, locked code/data hash, independent replicate IDs, raw append-only JSONL, precomputed analysis.py, summary.json, verdict.json, REPORT.md, stdout/stderr, timing/memory, claim ledger. All negative findings retained. Check raw rows have job/test ID, seed, code SHA at start, config/data hashes, n,m,K,r, realized W norm/rank bound, R/eps, assumption status, true oracle gain where known, selected coefficients, LCB, penalties, decision, measured gain, runtime, model bytes and reason. Fail closed if nonfinite. Gate outcomes PASS/FAIL/OUT_OF_SCOPE/INCOMPLETE/NO_UPDATE; NO_UPDATE is not success.

# 11. Paper strategy and adversarial review

Candidate title: "Certifying Continuous Model Updates under Distribution Shift via Shared Directional Confidence." Main message: paired squared-loss algebra reduces uncertainty in target risk improvement to a low-dimensional vector; certify continuous convex mixtures with one honest joint event using feature geometry, and characterize the cost of nonidentifiable update directions. Contributions are a candidate package until novelty and experiments pass, not inherent novelty of its ingredients.

Figures: (1) V5/V6 failure map, (2) geometry of b uncertainty / concave policy objective, (3) label budget versus certification power at matched error, (4) risk/coverage/label budget under drift sensitivity, (5) task-level paired benchmark, (6) oracle geometry vs observed uncertainty.

Reviewer questions: Why isn't this AML + safe stacking? Answer with T12 only if proved distinct and empirical gains; otherwise kill. What if structural class is false? Show assumption-conditional curves and known-ratio independent evidence, no false universal claim. Can strong modern retraining beat it? Report all matched baselines. Why bounded loss? Define clipped estimand explicitly and secondary raw metrics; optionally use raw squared theorem with independently justified noise bound. What if data shift in Y|X? T10 impossibility and explicit rho. Does averaging seeds fake significance? Task-family inference. Are all certificates safe? Only under declared assumptions, expected risk, not every point or observed split.

# 12. Source and status ledger

Repository evidence at pinned SHA: [status](https://github.com/lhaochen118-ship-it/ECG/blob/0b3b08f9497a10b89a0f741b75faa31c5f042dcc/research_v5/STATUS_V5.md), [final report](https://github.com/lhaochen118-ship-it/ECG/blob/0b3b08f9497a10b89a0f741b75faa31c5f042dcc/research_v5/FINAL_REPORT_V5.md), [E3b](https://github.com/lhaochen118-ship-it/ECG/blob/0b3b08f9497a10b89a0f741b75faa31c5f042dcc/research_v5/results/E3b-REAL/FULL_RESULT.md), [frozen base code](https://github.com/lhaochen118-ship-it/ECG/blob/0b3b08f9497a10b89a0f741b75faa31c5f042dcc/research_v5/track_e/frozen_base_crb.py), [ratio set](https://github.com/lhaochen118-ship-it/ECG/blob/0b3b08f9497a10b89a0f741b75faa31c5f042dcc/research_v5/track_s/ratio_set.py). V6 saved ZIP read locally. Literature search is targeted; full text theorem audit remains W0. See PRIOR_ART_AND_KILL_GATES.md.

**No full V7 simulations or real-dataset experiments have been run in this turn.** The delivered reference code validates algebra, confidence bound computation and numerical checks; it is not a production model, full pipeline, or conference acceptance forecast.

# Appendix A. Mechanism probe executed in this turn

Unregistered diagnostic, not W2: 2,000 independent replicates per cell, 8 equal bins, independent Bernoulli labels with common mean .6 (beneficial) or .5 (null), F=.5, fixed candidate=.6, exact known shared-intercept model. Compare unregularized rank-one VECTOR ray, pooled scalar one-sided Hoeffding and local Bonferroni Hoeffding. Both pooled methods exploit the same common-mean assumption; the local method does not. These are not data from ECG real tasks.

| n_V | VECTOR any cert | Pooled scalar any cert | Local any cert | Local mean active mass |
|---:|---:|---:|---:|---:|
| 128 | 9.7% | 46.3% | 3.8% | 0.49% |
| 512 | 82.3% | 98.0% | 38.55% | 5.84% |
| 2048 | 100% | 100% | 99.7% | 50.71% |

Under the null, VECTOR had 0/2000 positive certs in each of the three cells; pooled scalar had .65%, .85%, .90%; local any-cert .25%, .45%, .50%. No claim of calibration beyond this toy mechanism. The negative result is important: simple pooled scalar beats generic rank-ball in rank 1. Pooling benefit alone is not novelty.

## A.1 Follow-up: feature-only confidence geometry selector (proposed, not implemented)

For rank one W=u v^T where ||u||2=1, if all entries of v are nonnegative (or all nonpositive), all feasible Wa lie on a single ray. For one-sided lower bound use sigma sqrt(2 log(1/alpha))||Wa||2 by scalar Hoeffding. If signed both ways use two-sided constant sigma sqrt(2 log(2/alpha)). Establish sign/collinearity algebraically, not a loose numerical test; if approximate rank one, include residual subspace or use general bound. In general, a coordinatewise simultaneous bound is sigma sqrt(2 log(2K/alpha)) sum_k a_k||W_k||2. This can be tighter than rank ball on sparse directions. Choose certificate type from frozen feature geometry BEFORE yV (e.g. deterministic minimization of average valid bound over fixed simplex design points); retain chosen type in lock. If taking pointwise min of rank and coordinate bounds, split alpha into alpha/2 each and use simultaneous events. Never take min of two unadjusted confidence bounds after labels. For single one-sided ray T3 revised can exactly match the pooled scalar comparator, not exceed the information limit. W2 must compare against it. For mixed directions, study which bound dominates and derive directional complexity lower bound rather than claim universal superiority.

Appendix status: mechanism probe and 20 reference tests actually ran; feature-only selector is a proposed extension after diagnostic, requires a freshly locked protocol and separate experiments. No native or registered full V7 experiment ran.

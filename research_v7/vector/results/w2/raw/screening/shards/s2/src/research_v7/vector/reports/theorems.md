# C0-04 — Formal proof audit (T1–T7, T10, T13–T15 reviewed; registered refinements proved; T8/T12 status)

Notation (spec §3). Transformed scale: y, f, candidates c_k in [0,1]. D (m x K), D[:,k] = c_k - f on target batch U
(size m); D_V the same on V (size n). A = {a >= 0, 1^T a <= 1}. Q = D^T D/m, b = D^T(m_T - f)/m. Structural model
m(x) - m0(x) = phi(x)^T theta + e(x), ||theta||_2 <= R, |e| <= eps_S on V, |e| <= eps_T on U, ||phi(x)|| <= 1.
C = D^T Phi_T/m (K x r). Weights W (n x K) depend on features only. b_hat = b0 + W^T(y_V - m0V),
b0 = D^T(m0T - f)/m. M = C^T - Phi_V^T W. xi = y_V - m_S(X_V): conditionally independent, mean 0, sigma-sub-Gaussian
(sigma = 1/2 for labels in [0,1], Hoeffding's lemma). Everything below is conditional on all features (X_V, X_U).

## T1 exact contrast
(y-f)^2 - (y-f-d^T a)^2 = 2 d^T a (y-f) - (d^T a)^2 (expand the square). Averaging over U with E[y|x] = m_T(x):
Delta_U(a) = 2a^T b - a^T Q a. Q = D^T D/m is a Gram matrix, PSD. f_a = f + D a = (1 - 1^T a) f + sum_k a_k c_k is a
convex combination of [0,1] values, so f_a in [0,1] for all a in A without clipping (code: `contrast.predict`, which
is the deployed predictor and the certified one; A0-04). QED.

## T2 structural bias
b = b0 + C theta + D^T e_T/m. E[b_hat | features] = b0 + W^T Phi_V theta + W^T e_S. Hence
a^T(E b_hat - b) = (W a)^T Phi_V theta - (C^T a)^T theta + (W a)^T e_S - (D a)^T e_T / m
                = -(M a)^T theta + (W a)^T e_S - (D a)^T e_T/m.
By Cauchy–Schwarz and Hölder: |.| <= R ||M a||_2 + eps_S ||W a||_1 + eps_T ||D a||_1/m. Equality is attained in the
relaxed class (theta, e_S, e_T ranging independently over their balls) by theta = -R Ma/||Ma||,
e_S = eps_S sign(Wa), e_T = -eps_T sign(Da): the sum is exactly the support function. Not sharp when residuals at
identical covariates must agree or bounded means restrict theta (stated, not claimed). Verified numerically (A0-05).

## T3 uniform noise (spec) and T3* (registered refinement, proved here)
Let U (n x k) be an orthonormal basis of range(W), k <= rank bound min(n, r, K) (algebraic, `weights.rank_bound`; for
ridge W = Phi_V A, range(W) ⊂ col(Phi_V)). For every a: a^T W^T xi = (Wa)^T U U^T xi <= ||Wa|| ||U^T xi||. So it
suffices to bound the scalar ||U^T xi|| once, simultaneously for all a (including a chosen after seeing y_V).
**Lemma (mgf of the projected norm).** For lambda in (0, 1/2): E exp(lambda ||U^T xi||^2/sigma^2) <= (1-2 lambda)^{-k/2}.
Proof. Let g ~ N(0, I_k) independent of xi. exp(lambda ||z||^2/sigma^2) = E_g exp(sqrt(2 lambda) g^T z/sigma) for
z = U^T xi. By Fubini and the sub-Gaussian mgf of xi along the fixed vector U g:
E_xi exp(sqrt(2 lambda)(U g)^T xi/sigma) <= exp(lambda ||U g||^2) = exp(lambda ||g||^2) (U orthonormal).
E_g exp(lambda ||g||^2) = (1-2 lambda)^{-k/2}. QED.
Markov: P(||U^T xi||^2 >= sigma^2 s) <= (1-2 lambda)^{-k/2} e^{-lambda s}. Setting the right side to alpha:
s(lambda) = [log(1/alpha) + (k/2) log(1/(1-2 lambda))]/lambda, c = sigma sqrt(s(lambda)).
lambda = 1/4 gives s = 4[log(1/alpha) + (k/2) log 2], i.e. the spec's c_T3 = 2 sigma sqrt(log(1/alpha) + (k/2) log 2).
Any lambda fixed before labels is valid; `noise_ball.c_t3opt` minimises s numerically (deterministic in (alpha, k))
and takes min with lambda = 1/4, so c_T3* <= c_T3 always. At alpha = .05, sigma = .5: k = 1: 1.518 vs 1.828;
k = 4: 1.961 vs 2.093; k = 32: 3.734 vs 3.753. Hsu–Kakade–Zhang (2012) Thm 1 for this projection gives
sigma sqrt(k + 2 sqrt(k t) + 2t), t = log(1/alpha); the W0 audit checks c_T3* <= c_HKZ for k = 1..64 (C0-04 row).
Scope: fixed-time, W fixed before labels; several W chosen after labels need alpha split (used by `prepare_union`).

## Registered geometries (one-sided suffices for T4 safety)
- **coord.** Event E_c = {W_k^T xi <= sigma ||W_k|| sqrt(2 log(K/alpha)) for all k}. Each is a one-sided
  sub-Gaussian tail with variance proxy sigma^2 ||W_k||^2: P(fail_k) <= alpha/K; union bound gives P(E_c^c) <= alpha.
  On E_c, for a >= 0: a^T W^T xi = sum a_k W_k^T xi <= c sum a_k ||W_k||. Independent of rank (no rank estimate).
- **ray.** If W = u v^T exactly (r = 1, ridge: W = Phi_V A with Phi_V one column) and v has one sign, then
  a^T W^T xi = (v^T a)(u^T xi) and sign(v^T a) is fixed for a in A; one one-sided tail at alpha:
  bound sigma ||u|| sqrt(2 log(1/alpha)) |v^T a| = c ||W a||. The rank-one property is structural (r = 1), never
  inferred numerically from W (A0-26: an approximately rank-one W with r = 2 is never treated as rank one).
- **ray2.** W = u v^T exactly, any sign of v: |a^T W^T xi| <= |v^T a| |u^T xi| and P(|u^T xi| > sigma||u|| z) <=
  2 exp(-z^2/2) => c = sigma sqrt(2 log(2/alpha)). Sharper than the k = 1 ball (2.716 sigma vs 3.04 sigma at .05).
- **select (A.1).** Choose the geometry minimising the mean noise term over a fixed simplex design (seed 7031):
  a function of features only, so the chosen event still has probability >= 1 - alpha.
- **union.** Prepare two geometries at alpha/2 each; on the intersection (prob >= 1 - alpha) both bounds hold, so
  max over geometries of the max LCB is valid.
- **ridge path / colopt (T8 restricted).** For column k, minimise R ||C_k - Phi^T w|| + c ||w|| over w. By KKT a
  minimiser of a sum of two Euclidean norms lies on w(mu) = Phi(Phi^T Phi + mu I)^{-1} C_k, mu >= 0; the 1-D search is
  exact up to tolerance; ANY mu gives a feature-only W, so validity does not depend on the search. The rank bound
  holds (columns in col(Phi)).

## T4 batch safety
On the noise event E (prob >= 1 - alpha, conditional on features), for all a in A simultaneously:
a^T b_hat - a^T b = a^T(E b_hat - b) + a^T W^T xi <= beta(a) = bias(a) + noise(a) (T2 + geometry). Hence
L_U(a) = 2a^T b_hat - a^T Q a - 2 beta(a) <= 2 a^T b - a^T Q a = Delta_U(a). The rule deploys a_hat only if
L_U(a_hat) > gamma (+ tol), with L recomputed in numpy at the projected a_hat (the solver only proposes). So
{deploy with Delta_U(a_hat) <= gamma} ⊂ E^c: probability <= alpha. No factor for the continuum of a or the scale of a.
Fallback a = 0 gives exactly f (A0-16).

## T5 population safety
Target batch U i.i.d. from P_T, independent of V. Summands d_k(m_T - f) lie in [-1, 1], so Hoeffding gives
P(|b_k - b_k^pop| > t) <= 2 exp(-m t^2/2); with t_b = sqrt(2 log(4K/delta)/m) each k fails w.p. <= delta/(2K), all K
together <= delta/2. Entries d_j d_k in [-1, 1]: t_Q = sqrt(2 log(4K^2/delta)/m), all K^2 entries <= delta/2. On both
events, for a in A: |2a^T(b - b^pop)| <= 2 t_b ||a||_1 and |a^T(Q - Q^pop)a| <= t_Q ||a||_1^2 (a >= 0). So
L_T = L_U - 2 t_b||a||_1 - t_Q||a||_1^2 <= Delta_T(a) on the union of events: error <= alpha + delta. W depends on U, which is allowed because the
population events do not involve W. (Code: `certificate.population_terms`; the coverage of the realised
certificate is tested in A0-12 and V2-16.)

## T6 oracle certificate regret (two-sided geometries only)
On a two-sided event (ball, ray2): |a^T(b_hat - b)| <= beta(a) for all a, so |L_U(a) + 2beta(a) - Delta_U(a)| <= 2beta(a),
i.e. Delta_U(a) - 4beta(a) <= L_U(a) <= Delta_U(a). Let a* maximise Delta_U and a_hat be the certified point with
optimisation gap eta = max(0, L_U(a*) - L_U(a_hat)) (L_U(0) = 0 for the fallback). Then
Delta_U(a_hat) >= L_U(a_hat) >= L_U(a*) - eta >= Delta_U(a*) - 4beta(a*) - eta. For the one-sided coord/ray events
only the left inequality of T4 holds, so T6 is claimed only for ball/ray2 (checked in W2 on `vec_t3`, A0-15).

## T7 geometry and no-overlap identification
If eps = 0 and no noise, b is determined by theta through C theta; directions with C^T a in range(Phi_V^T) are
identified (choose w with Phi_V^T w = C^T a: M a = 0). If v in ker(Phi_V) (e.g. a feature that is constant 0 on the
source support but 1 on the target), theta = +-v give identical source laws and target moments differing by
2a^T C v; with bounded means (m0 = .5, small v) both are valid models, so any honest bound must contain both:
A0-17 reproduces the construction and checks that VECTOR never certifies there; V2-14 (S4) measures it at scale.

## T10 impossibility under unknown concept shift
Two target laws with identical X and identical source labels, target mean 0 vs 1 on a positive-mass region where
the patch changes predictions (f = .5 -> .5 + s): gains 2s(1 - .5) - s^2 = s - s^2 and 2s(0 - .5) - s^2 = -s - s^2. The observed data law is
identical, so any test valid at alpha in the harmful model deploys with probability <= alpha in the beneficial one.
V2-13 (S3) is the out-of-scope stress that shows harmful certification when the assumption is violated.

## T13 closed-form ray
For v in A with 1^T v = 1 and a = t v, t in [0,1]: every beta term is positively homogeneous of degree 1, so
L(t v) = 2t s(v) - t^2 q(v), s = v^T b_hat - beta(v) (- t_b in population mode), q = v^T Q v (+ t_Q). Concave
quadratic in t: q > 0 => t* = clip(s/q, 0, 1); q = 0 => t* = 1 if s > 0 else 0. A nonzero certificate exists iff
max_v s(v) > 0 (gamma = 0, exact arithmetic). Implemented in `certificate.ray_optimum`, tested in A0-14.

## T14 design-aligned rate (ridge)
Phi_V^T Phi_V >= n l_min I, lambda = n lambda0. W a = Phi_V (Phi_V^T Phi_V + n lambda0 I)^{-1} C^T a. In the eigenbasis
of Phi_V^T Phi_V (eigenvalues n l_i): ||W a||^2 = sum n l_i z_i^2/(n l_i + n lambda0)^2 <= ||z||^2/(n l_min),
z = C^T a in that basis. M a = C^T a - Phi_V^T W a = [n lambda0/(n l_i + n lambda0)] z_i => ||M a|| <=
lambda0/(l_min + lambda0) ||C^T a||. Hence beta(a) <= ||C^T a|| [R lambda0/(l_min + lambda0) + c/sqrt(n l_min)]
(eps = 0): the error scales with alignment of a and r, not with J*K local tests.

## T15 restricted-class separation (sanity result)
Local method: bin j has n/J labels; testing "Ber(.5) vs Ber(.5 + h)" with level alpha/J; by Pinsker and
KL(Ber(.5 + h)||Ber(.5)) <= 4h^2 (chi-square bound), total variation between the n/J-sample laws <= sqrt(2 (n/J) h^2),
so P_h(active bin) <= alpha/J + sqrt(2(n/J) h^2), and the expected active target mass obeys the same bound.
Pooled: Hoeffding lower bound mean(Y) - t, t = sqrt(log(2/alpha)/(2n)); if t < h/4 the full patch has certified gain
2h(mean(Y) - t - .5) - h^2 > 0 on the event, so n > 8 log(2/alpha)/h^2 suffices. Linear-in-J separation for
*per-bin* certification without pooling only; not a dominance claim. Checked empirically in V2-18 (`j1_rep`).

## T8 / T12 status
- T8 (weight optimisation): proved only as "tightest within this bias+noise bound and linear class, per direction"
  (ridge-path argument above). Not claimed minimax. OPEN for joint (all-a) optimality.
- T12 (paper-level rate separation vs per-bin certificates and weighted LTT, with lower bounds): OPEN. Novelty plan:
  W2 J1/T15 and the V2-19 label-cost comparison are evidence only; a proof would need matching lower bounds in
  aligned vs non-aligned directions.

## T9, T11
T9 (sharp TV penalty) is the V6 SABER result (sqrt-kappa chord), reproduced in A0-18. T11: union bound over the
registered checkpoints with alpha_l = alpha 6/(pi^2 (l+1)^2), sum < alpha (A0-25, V2-20).

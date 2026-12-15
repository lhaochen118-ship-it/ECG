# SABER Method, Theorems and Proof Obligations V6.0

## 1. Exact mathematical contract

Let \(P_S\) and \(P_T\) be source and target distributions. On active support:

\[
P_T(Y\mid X)=P_S(Y\mid X).
\]

Let \(w(x)=dP_T^X/dP_S^X(x)\). For bin \(B_j\):

\[
dP_T(x\mid B_j)=
\frac{w(x)}{E_S[w(X)\mid B_j]}dP_S(x\mid B_j).
\]

For fixed scale a, define:

\[
D_{j,a}(x,y)=\ell(y,F(x))-\ell(y,f_{j,a}(x)).
\]

Let \(m_{j,a}(x)=E[D_{j,a}\mid X=x]\). Covariate shift makes m common to source and target.

### 1.1 Transfer penalty derivation

\[
\mu_{T,j}(a)-\mu_{S,j}(a)=
\frac{\operatorname{Cov}_S(w(X),m_{j,a}(X)\mid B_j)}
{E_S[w(X)\mid B_j]}.
\]

If \(w\in[a_j^w,b_j^w]\) and \(m\in[-B_{j,a},B_{j,a}]\), Grüss gives:

\[
|\operatorname{Cov}(w,m)|
\leq\frac{(b_j^w-a_j^w)(2B_{j,a})}{4}.
\]

Since \(E[w]\geq a_j^w\):

\[
|\mu_T-\mu_S|
\leq\frac{B_{j,a}}2
\left(\frac{b_j^w}{a_j^w}-1\right).
\]

If log w is L_w-Lipschitz on a bin of diameter h_j:

\[
b_j^w/a_j^w\leq e^{L_wh_j}.
\]

Therefore:

\[
\mu_{T,j}(a)\geq\mu_{S,j}(a)
-\frac{B_{j,a}}2(e^{L_wh_j}-1).
\]

This is the only permitted shift penalty in the first implementation. Do not replace L_w with an empirical heuristic and continue to call the result finite-sample certified.

## 2. Betting lower confidence sequence

For \(D_i\geq-B\), threshold \(\theta>-B\), and \(\lambda\in[0,1]\):

\[
Z_i(\theta)=\frac{D_i-\theta}{B+\theta}\geq-1.
\]

Under \(E[D_i\mid\mathcal F_{i-1}]\leq\theta\):

\[
E[1+\lambda Z_i(\theta)\mid\mathcal F_{i-1}]\leq1.
\]

Thus \(M_n^\lambda(\theta)=\prod_i(1+\lambda Z_i(\theta))\) is a nonnegative supermartingale. A fixed convex mixture over lambda remains a supermartingale.

For each fixed theta, Ville gives:

\[
P(\sup_n E_n(\theta)\geq1/\alpha_{j,a})\leq\alpha_{j,a}.
\]

Monotonicity:

\[
\frac{dZ_i(\theta)}{d\theta}
=-\frac{B+D_i}{(B+\theta)^2}\leq0.
\]

If the inverted lower endpoint L_n exceeds the true mean, the e-process at the true mean must have crossed. Hence:

\[
P(\exists n:L_n>\mu)\leq\alpha_{j,a}.
\]

## 3. Target-mass confidence set

For each bin j, \(N_j\sim Binomial(m,q_j)\) marginally. Clopper–Pearson intervals with two-sided tail \(\delta/(2J)\) give:

\[
P(\forall j:q_j\in[q_j^L,q_j^U])\geq1-\delta.
\]

Intersect with the simplex. The empirical mass vector must be inside the set; otherwise fail closed.

## 4. Target-risk lower bound

On the joint event:
- every source conditional mean exceeds its lower confidence sequence;
- target mass belongs to Q;
- the shift penalty bound holds;

\[
\begin{aligned}
\Delta_T(\mathbf a^\star)
&=\sum_jq_j^\star\mu_{T,j}(a_j^\star)\\
&\geq\sum_jq_j^\star(L_{j,a_j^\star}-\kappa_{j,a_j^\star})\\
&\geq\min_{q\in Q}\sum_jq_j(L_{j,a_j^\star}-\kappa_{j,a_j^\star})\\
&=LCB_T.
\end{aligned}
\]

The joint event has probability at least \(1-\alpha-\delta\) by a union bound. The local scale vector may depend on V because all registered scales are covered simultaneously.

## 5. Theorem checklist

| ID | Statement | Proof technique | Status |
|---|---|---|---|
| T1 | Within-bin source-to-target conditional gain transfer | Change of measure + Grüss | Must prove |
| T2 | Exact-bin ratio special case | Direct identity | Must prove |
| T3 | Huber/Lipschitz displacement bound | Lipschitz loss | Must prove and test |
| T4 | Simultaneous betting confidence sequences | Supermartingale + Ville + inversion + union bound | Must prove |
| T5 | Target-mass robust LP certificate | CP + uncertainty-set optimization | Must prove |
| T6 | LP sharpness over declared set | Feasible worst-case construction | Must prove |
| T7 | Predictable adaptive allocation validity | Time-uniform CS and predictable sampling | Optional |
| T8 | Two-resource sample-complexity upper bound | Conditional-mean and target-mass concentration | Research target |
| T9 | Matching labeled/unlabeled lower bound | Le Cam / two-point testing | Research target |
| T10 | Finite-population without-replacement extension | Without-replacement betting CS | Optional |

T8/T9 are not prerequisites for a prototype, but are required if the paper claims a minimax resource frontier.

## 6. What invalidates the theorem

- Conditional concept shift: \(P_T(Y|X)\ne P_S(Y|X)\).
- Unbounded or unsupported density ratio on an active bin.
- L_w selected after observing validation labels.
- Validation labels used to choose G, M_j, bins or scale grid.
- Time dependence not covered by the declared conditional-mean filtration.
- Different prediction function at deployment.
- Incorrect Huber Lipschitz constant or unbounded patch displacement.

State these limits explicitly.

"""Sufficient-dimension-reduction baselines (pure numpy; scikit-learn only for the sMAVE lasso step).

References
----------
* Xia, Y., Tong, H., Li, W. K. and Zhu, L.-X. (2002). An adaptive estimation of dimension reduction space.
  Journal of the Royal Statistical Society B 64(3), 363-410.  (OPG, MAVE, refined MAVE / rMAVE)
* Wang, Q. and Yin, X. (2008). A nonlinear multi-dimensional variable selection method for high dimensional
  data: Sparse MAVE. Computational Statistics & Data Analysis 52(9), 4512-4520.  (sMAVE)

API (deterministic given ``seed``; x (n, d) float, y (n,) float).  Every function returns an orthonormal basis
B (d, r) of the estimated central-mean subspace in the ORIGINAL x coordinates, columns ordered by importance
(eigenvalues of the average outer product of the fitted local gradients), each column sign-normalised so that its
largest-magnitude entry is positive.

    opg(x, y, r, seed=0, n_anchor=None, h=None)
    mave(x, y, r, seed=0, refined=False, max_iter=30, tol=1e-6, n_anchor=None)
    smave(x, y, r, seed=0, lam=None, max_iter=30, tol=1e-6, n_anchor=None, refined=True)

``LAST_INFO`` (module-level dict) describes the last call: method, n_anchor, h (full-space rule-of-thumb
bandwidth), h_median (median per-anchor bandwidth actually used), iters, converged, fallback (bool),
fallback_reason, and for sMAVE lam / alpha / df / support.

Coordinates.  OPG and MAVE work on whitened data z = (x - mean) S^{-1/2} (S = sample covariance, eigenvalues
floored at 1e-10 * max).  A direction beta_z in z space is the x-space direction S^{-1/2} beta_z (u = z beta_z =
(x - mean) S^{-1/2} beta_z); the basis is mapped back that way and then orthonormalised by QR (column order kept).
sMAVE works on coordinate-wise standardised data (centre, divide by sd, no rotation) so that the l1 penalty acts
on the original variables; zero rows of B survive both QR and the diagonal back-map, so the selected support is
exact in x coordinates.

Kernel and bandwidth (documented rule of thumb).  Gaussian product kernel, weights normalised to sum to 1 at every
anchor.  Full p-dimensional space (OPG, MAVE weights): Silverman-type h0 = (4/(p+2))^{1/(p+4)} n^{-1/(p+4)} on
standardised coordinates, floored per anchor at the distance to its k-th nearest neighbour,
k = max(2(p+1), 10), so that every local linear fit has an effective sample of order 2(p+1) (in p = 50 the
Silverman h alone leaves only one or two points with non-negligible weight).  rMAVE / sMAVE recompute weights
each iteration in the r-dimensional projection B^T z (whitened by its own r x r covariance) with the same rule
for p = r.  A user ``h`` (opg only) replaces the rule and disables the floor.

Local linear solves are ridge-regularised: + (ridge + 1e-4 * trace(C)/p) I with ridge = 1e-6 (C = local weighted
covariance), and the (dr) x (dr) B-update system gets + 1e-6 (1 + trace(D)/(dr)) I, so all solves are well posed.
In sMAVE a lasso candidate that is not a rank-r basis (an all-zero column) is rejected; the unpenalised update is
always admissible.

Algorithms
----------
OPG: at m anchors (m = min(n, 300) by default, drawn with ``seed``), local linear fit of y on z gives gradient b_j;
     B = top-r eigenvectors of (1/m) sum_j b_j b_j^T.
MAVE: initialise B from OPG; alternate (a) local linear fits (a_j, b_j) of y on B^T(z_i - z_j) at the anchors and
     (b) the weighted least-squares update of vec(B) minimising sum_j sum_i w_ij (y_i - a_j - b_j^T B^T z_ij)^2,
     followed by QR.  The normal equations of (b) are formed in closed form from dense (n, m) weights:
     D_kl = Z^T diag(W (b_k b_l)) Z - M^T diag(b_k b_l) Z_A - (.)^T + Z_A^T diag(w b_k b_l) Z_A
     (M = W^T Z, Z_A = anchor rows), so nothing of size m * n * d is materialised.  refined=False: weights fixed
     from the full-space kernel (MAVE).  refined=True: weights recomputed each iteration from B^T z (rMAVE).
     Stops when ||P_new - P_old||_F < tol or after max_iter.  At the end columns are rotated to the eigenvectors
     of (1/m) sum_j b_j b_j^T (importance order).
sMAVE: as (r)MAVE, but step (b) is the lasso  min_beta  beta^T D beta - 2 g^T beta + lam ||beta||_1  on
     beta = vec(B), solved with sklearn ``lasso_path`` on the Cholesky-equivalent least-squares problem
     (X = L^T, y~ = L^{-1} g, D = L L^T).  lam=None: at every iteration lam is chosen on a 15-point grid
     alpha_max * geomspace(1, 1e-3) plus alpha = 0 by the BIC-type rule of Wang & Yin (2008),
     BIC = log(RSS / m) + df log(n) / n, RSS = the kernel-weighted local residual sum of squares of (b),
     df = number of non-zero entries of B; only the training (x, y) are used.  lam=float in (0, 1]: fixed
     alpha = lam * alpha_max (alpha_max = smallest penalty giving B = 0).  Default refined=True.

Complexity (n points, m anchors, d dims, r directions).  Kernel weights O(n m d).  OPG local fits
O(n m d^2 + m d^3) (chunked GEMMs, memory O(n * 32 * d)).  One MAVE iteration O(n m r^2 + r^2 n d^2 + m r d^2
+ (d r)^3); one sMAVE iteration adds a 15-point lasso path on a (dr) x (dr) problem.  Measured on one thread,
n = 1024, r = 2, 30 iterations: d = 50 -> OPG 0.1 s, MAVE 0.4 s, rMAVE 0.7 s, sMAVE 2 s; d = 200 -> 0.9 / 1.7 /
1.9 / 3.9 s.  (Accuracy at d = 200 with n = 1024 and a dense true basis is poor for all four: the full-space OPG
start is close to uninformative there.)

Failure handling: any non-finite intermediate, singular QR or linear-algebra error inside the MAVE/sMAVE iterations
falls back to the OPG basis with LAST_INFO['fallback'] = True and the reason recorded; outputs are never NaN.
"""
from __future__ import annotations

import warnings

import numpy as np

LAST_INFO: dict = {}

RIDGE = 1e-6
RIDGE_REL = 1e-4
CHUNK = 32


# ----------------------------------------------------------------------------------------------- helpers
def _check(x, y, r):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float).ravel()
    if x.ndim != 2 or y.shape[0] != x.shape[0]:
        raise ValueError("x must be (n, d) and y (n,)")
    if not (np.all(np.isfinite(x)) and np.all(np.isfinite(y))):
        raise ValueError("x and y must be finite")
    n, d = x.shape
    if not 1 <= int(r) <= d:
        raise ValueError("need 1 <= r <= d")
    if n < 3:
        raise ValueError("need n >= 3")
    return x, y, int(r)


def _whiten(x):
    """z = (x - mu) T with T = S^{-1/2}; returns z, T (x-direction of a z-direction beta is T beta)."""
    mu = x.mean(0)
    xc = x - mu
    S = xc.T @ xc / max(x.shape[0] - 1, 1)
    ev, V = np.linalg.eigh(S)
    ev = np.maximum(ev, 1e-10 * max(ev.max(), 1e-300))
    T = (V / np.sqrt(ev)) @ V.T
    return xc @ T, T


def _scale(x):
    mu = x.mean(0)
    sd = x.std(0, ddof=1)
    sd = np.where(sd > 0, sd, 1.0)
    return (x - mu) / sd, np.diag(1.0 / sd)


def _silverman(n, p):
    return (4.0 / (p + 2)) ** (1.0 / (p + 4)) * n ** (-1.0 / (p + 4))


def _anchors(n, m, seed):
    if m >= n:
        return np.arange(n)
    return np.sort(np.random.default_rng(seed).choice(n, m, replace=False))


def _weights(F, idx, h=None):
    """Dense Gaussian kernel weights (n, m) at anchors F[idx], columns sum to 1.

    h=None: per-anchor bandwidth max(Silverman(n, p), dist to k-th NN), k = max(2(p+1), 10). Else fixed h."""
    n, p = F.shape
    A = F[idx]
    sq = np.einsum("ij,ij->i", F, F)
    D2 = sq[:, None] + sq[idx][None, :] - 2.0 * (F @ A.T)
    np.maximum(D2, 0.0, out=D2)
    D2[idx, np.arange(len(idx))] = 0.0
    if h is None:
        h0 = _silverman(n, p)
        k = min(n - 1, max(2 * (p + 1), 10))
        dk = np.partition(D2, k, axis=0)[k]
        h2 = np.maximum(h0 * h0, dk)
    else:
        h0 = float(h)
        h2 = np.full(len(idx), h0 * h0)
    h2 = np.maximum(h2, 1e-300)
    W = np.exp(-D2 / (2.0 * h2[None, :]))
    W /= W.sum(0, keepdims=True)
    return W, h0, float(np.sqrt(np.median(h2)))


def _local_slopes(F, y, W):
    """Weighted local linear slopes at each anchor: b_j = (C_j + lam I)^{-1} c_j (slope is invariant to the centring
    point).  Returns b (m, p), weighted means my (m,), mF (m, p)."""
    n, p = F.shape
    m = W.shape[1]
    my = W.T @ y
    mF = W.T @ F
    c = W.T @ (F * y[:, None]) - mF * my[:, None]
    if p <= 8:
        C = np.einsum("nj,na,nb->jab", W, F, F)
    else:
        C = np.empty((m, p, p))
        for s in range(0, m, CHUNK):
            Wc = W[:, s:s + CHUNK]
            q = Wc.shape[1]
            C[s:s + q] = ((F[:, None, :] * Wc[:, :, None]).reshape(n, q * p).T @ F).reshape(q, p, p)
    C -= mF[:, :, None] * mF[:, None, :]
    tr = np.trace(C, axis1=1, axis2=2) / p
    lam = RIDGE + RIDGE_REL * np.maximum(tr, 0.0)
    C[:, np.arange(p), np.arange(p)] += lam[:, None]
    b = np.linalg.solve(C, c[:, :, None])[:, :, 0]
    return b, my, mF


def _orth(B):
    Q, R = np.linalg.qr(B)
    dg = np.abs(np.diag(R))
    if not np.all(np.isfinite(Q)) or dg.min() <= 1e-10 * max(dg.max(), 1e-300):
        raise np.linalg.LinAlgError("rank-deficient basis")
    return Q * np.sign(np.where(np.diag(R) == 0, 1.0, np.diag(R)))


def _canon(B):
    """Orthonormalise (column order kept) and fix signs: largest-|entry| of each column positive."""
    Q = _orth(B)
    j = np.argmax(np.abs(Q), axis=0)
    s = np.sign(Q[j, np.arange(Q.shape[1])])
    return Q * np.where(s == 0, 1.0, s)


def _to_x(T, Bw):
    return _canon(T @ Bw)


def _opg_core(z, y, r, idx, h):
    W, h0, hmed = _weights(z, idx, h)
    b, _, _ = _local_slopes(z, y, W)
    M = b.T @ b / len(idx)
    ev, V = np.linalg.eigh(M)
    Bz = V[:, ::-1][:, :r]
    return Bz, W, h0, hmed, ev[::-1][:r]


# ----------------------------------------------------------------------------------------------- OPG
def opg(x, y, r, seed=0, n_anchor=None, h=None):
    """Outer product of gradients (Xia et al. 2002). Returns orthonormal B (d, r) in x coordinates."""
    x, y, r = _check(x, y, r)
    n, d = x.shape
    m = min(n, 300) if n_anchor is None else max(2, min(n, int(n_anchor)))
    idx = _anchors(n, m, seed)
    z, T = _whiten(x)
    Bz, _, h0, hmed, ev = _opg_core(z, y, r, idx, h)
    LAST_INFO.clear()
    LAST_INFO.update(method="opg", n_anchor=m, h=h0, h_median=hmed, iters=0, converged=True, fallback=False,
                     fallback_reason=None, eigvals=ev.tolist())
    return _to_x(T, Bz)


# ----------------------------------------------------------------------------------------------- MAVE family
def _step_a(F, y, B, W, idx):
    """Local linear fits of y on v = F B at anchors: a_j (value at anchor), b_j (m, r)."""
    V = F @ B
    b, my, mV = _local_slopes(V, y, W)
    a = my + np.einsum("jk,jk->j", b, V[idx] - mV)
    return a, b


def _step_b_normal(F, y, W, idx, a, b):
    """Normal equations D beta = g (beta = vec(B), column-stacked) and c0 for
    sum_j sum_i w_ij (y_i - a_j - b_j^T B^T (F_i - F_j))^2 = c0 - 2 g.beta + beta.D.beta."""
    n, d = F.shape
    r = b.shape[1]
    FA = F[idx]
    wsum = W.sum(0)
    M = W.T @ F
    Wy = W.T @ y
    D = np.empty((r * d, r * d))
    for k in range(r):
        for l in range(k, r):
            bb = b[:, k] * b[:, l]
            ci = W @ bb
            A = F.T @ (ci[:, None] * F)
            t2 = M.T @ (bb[:, None] * FA)
            t4 = FA.T @ ((wsum * bb)[:, None] * FA)
            blk = A - t2 - t2.T + t4
            D[k * d:(k + 1) * d, l * d:(l + 1) * d] = blk
            if l != k:
                D[l * d:(l + 1) * d, k * d:(k + 1) * d] = blk.T
    g = np.empty(r * d)
    for k in range(r):
        bk = b[:, k]
        g[k * d:(k + 1) * d] = F.T @ (y * (W @ bk) - W @ (a * bk)) - FA.T @ (bk * (Wy - a * wsum))
    c0 = float(W.sum(1) @ (y * y) - 2.0 * a @ Wy + (a * a) @ wsum)
    D = 0.5 * (D + D.T)
    lamD = RIDGE * (1.0 + np.trace(D) / (r * d))
    D[np.diag_indices_from(D)] += lamD
    return D, g, c0


def _proj_weights(F, B, idx):
    V = F @ B
    _, T = _whiten(V)
    return _weights((V - V.mean(0)) @ T, idx, None)


def _lasso_step(D, g, c0, n, m, lam, r):
    """Lasso B-update on beta = vec(B): min beta.D.beta - 2 g.beta + pen ||beta||_1 (D = L L^T, LS form via sklearn).

    Candidates that would not be a rank-r basis (an all-zero column of B, or condition number > 1e8) are rejected;
    the unpenalised solution (alpha = 0) is always a candidate, so a valid update always exists."""
    import scipy.linalg as sla
    from sklearn.linear_model import lasso_path
    p = g.shape[0]
    L = np.linalg.cholesky(D)
    ols = sla.cho_solve((L, True), g)
    amax = np.max(np.abs(g)) / p                       # sklearn alpha at which the lasso solution is 0
    if not amax > 0:
        return ols, dict(alpha=0.0, df=int(np.count_nonzero(ols)), lam=0.0)
    alphas = amax * (np.geomspace(1.0, 1e-3, 15) if lam is None else np.array([float(lam)]))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        _, coefs, _ = lasso_path(L.T, sla.solve_triangular(L, g, lower=True), alphas=alphas,
                                 max_iter=5000, tol=1e-7)
    cand = np.vstack([coefs.T, ols[None]])
    al = np.r_[alphas, 0.0]
    df = np.count_nonzero(cand, axis=1)
    sv = np.linalg.svd(cand.reshape(len(cand), r, -1), compute_uv=False)
    ok = (sv[:, -1] > 1e-8 * np.maximum(sv[:, 0], 1e-300)) & (df > 0)
    ok[-1] = True
    if lam is None:
        rss = c0 - 2.0 * cand @ g + np.einsum("ap,pq,aq->a", cand, D, cand)
        rss = np.maximum(rss, 1e-12 * max(c0, 1e-300))
        crit = np.where(ok, np.log(rss / m) + df * np.log(n) / n, np.inf)
        i = int(np.argmin(crit))
    else:
        i = 0 if ok[0] else len(cand) - 1
    return cand[i], dict(alpha=float(al[i]), df=int(df[i]), lam=float(al[i] / amax))


def _mave_core(F, y, B0, idx, W_fixed, refined, max_iter, tol, lasso=False, lam=None):
    n, d = F.shape
    m = len(idx)
    r = B0.shape[1]
    B = _orth(B0)
    info = dict(iters=0, converged=False)
    hmed = None
    for it in range(1, max_iter + 1):
        if refined:
            W, _, hmed = _proj_weights(F, B, idx)
        else:
            W = W_fixed
        a, b = _step_a(F, y, B, W, idx)
        D, g, c0 = _step_b_normal(F, y, W, idx, a, b)
        if lasso:
            beta, li = _lasso_step(D, g, c0, n, m, lam, r)
            info.update(li)
        else:
            beta = np.linalg.solve(D, g)
        Bn = beta.reshape(r, d).T
        if not np.all(np.isfinite(Bn)):
            raise FloatingPointError("non-finite B update")
        Bn = _orth(Bn)
        delta = np.linalg.norm(Bn @ Bn.T - B @ B.T)
        B = Bn
        info["iters"] = it
        if delta < tol:
            info["converged"] = True
            break
    # importance ordering: rotate to eigenvectors of mean outer product of local slopes
    W = _proj_weights(F, B, idx)[0] if refined else W_fixed
    _, b = _step_a(F, y, B, W, idx)
    ev, Q = np.linalg.eigh(b.T @ b / m)
    B = B @ Q[:, ::-1]
    if not np.all(np.isfinite(B)):
        raise FloatingPointError("non-finite final B")
    info["h_proj_median"] = hmed
    return B, info


def _run_mave(x, y, r, seed, n_anchor, refined, max_iter, tol, method, lasso=False, lam=None):
    x, y, r = _check(x, y, r)
    n, d = x.shape
    m = min(n, 300) if n_anchor is None else max(2, min(n, int(n_anchor)))
    idx = _anchors(n, m, seed)
    z, Tw = _whiten(x)
    Bz0, W0, h0, hmed, _ = _opg_core(z, y, r, idx, None)
    B_opg = _to_x(Tw, Bz0)
    LAST_INFO.clear()
    LAST_INFO.update(method=method, n_anchor=m, h=h0, h_median=hmed, refined=bool(refined), fallback=False,
                     fallback_reason=None)
    try:
        with np.errstate(over="raise", divide="raise", invalid="raise", under="ignore"):
            if lasso:
                F, Ts = _scale(x)
                # OPG x-direction Tw Bz0 expressed in scaled coordinates: beta_s = Ts^{-1} Tw Bz0
                B0 = np.linalg.solve(Ts, Tw @ Bz0)
                Wf = None if refined else _weights(F, idx, None)[0]
                B, info = _mave_core(F, y, B0, idx, Wf, refined, max_iter, tol, lasso=True, lam=lam)
                out = _to_x(Ts, B)
                info["support"] = np.flatnonzero(np.any(np.abs(out) > 0, axis=1)).tolist()
            else:
                B, info = _mave_core(z, y, Bz0, idx, W0, refined, max_iter, tol)
                out = _to_x(Tw, B)
        LAST_INFO.update(info)
        return out
    except (np.linalg.LinAlgError, FloatingPointError, ValueError, ArithmeticError) as e:
        LAST_INFO.update(iters=0, converged=False, fallback=True, fallback_reason=f"{type(e).__name__}: {e}")
        return B_opg


def mave(x, y, r, seed=0, refined=False, max_iter=30, tol=1e-6, n_anchor=None):
    """MAVE (refined=False) / refined MAVE, rMAVE (refined=True) of Xia, Tong, Li & Zhu (2002), OPG-initialised.
    Returns orthonormal B (d, r) in x coordinates."""
    return _run_mave(x, y, r, seed, n_anchor, refined, max_iter, tol, "rmave" if refined else "mave")


def smave(x, y, r, seed=0, lam=None, max_iter=30, tol=1e-6, n_anchor=None, refined=True):
    """Sparse MAVE (Wang & Yin 2008): (r)MAVE with a lasso-penalised B-update on vec(B).
    lam=None -> BIC-type choice each iteration; lam in (0, 1] -> alpha = lam * alpha_max."""
    return _run_mave(x, y, r, seed, n_anchor, refined, max_iter, tol, "smave", lasso=True, lam=lam)

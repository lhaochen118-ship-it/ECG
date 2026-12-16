"""Simultaneous stochastic terms (T3 and registered sharper variants). All constants depend only on (alpha, sigma, k,
K) and on feature-only geometry, never on labels, so choosing among them BEFORE y_V keeps level alpha.

Noise model: conditional on features, xi = Y_V - m_S(X_V) has independent mean-zero sigma-sub-Gaussian coordinates
(bounded labels in [0,1] => sigma = 1/2 by Hoeffding's lemma), hence E exp(u^T xi) <= exp(sigma^2 ||u||^2 / 2).

Event used by the certificate (one-sided suffices for safety T4; two-sided where noted):
  ball  : |a^T W^T xi| <= c ||W a||_2  for all a            (k = rank upper bound of W)
  coord : W_k^T xi <= sigma ||W_k|| sqrt(2 log(K/alpha)) for all k  =>  a^T W^T xi <= sum_k a_k (...)  (a >= 0)
  ray   : W = u v^T exactly, v >= 0 or v <= 0  =>  a^T W^T xi = (v^T a) u^T xi, one scalar sub-Gaussian
  ray2  : W = u v^T exactly (r = 1 by construction, any sign of v) => |a^T W^T xi| = |v^T a| |u^T xi| <= ||W a|| *
          sigma sqrt(2 log(2/alpha)): two-sided scalar bound, sharper than the k = 1 ball (sqrt(2 log 40) < 3.04)
"""
from __future__ import annotations

import math

import numpy as np
from scipy.optimize import minimize_scalar


def _check(alpha, sigma, k):
    if not (np.isfinite(alpha) and 0.0 < alpha < 1.0):
        raise ValueError("alpha must be in (0,1)")
    if not (np.isfinite(sigma) and sigma >= 0.0):
        raise ValueError("sigma must be finite and >= 0")
    if int(k) != k or k < 0:
        raise ValueError("rank bound must be a nonnegative integer")


def c_t3(alpha, sigma, k):
    """Spec T3: c = 2 sigma sqrt(log(1/alpha) + (k/2) log 2)  (Gaussian integration with lambda = 1/4)."""
    _check(alpha, sigma, k)
    return 0.0 if k == 0 else 2.0 * sigma * math.sqrt(math.log(1.0 / alpha) + 0.5 * k * math.log(2.0))


def _chernoff_s(lam, alpha, k):
    return (math.log(1.0 / alpha) + 0.5 * k * math.log(1.0 / (1.0 - 2.0 * lam))) / lam


def c_t3opt(alpha, sigma, k):
    """T3* (registered refinement, proof in reports/theorems.md §T3*): for any fixed lambda in (0, 1/2),
    E exp(lambda ||U^T xi||^2 / sigma^2) <= (1 - 2 lambda)^(-k/2); Markov gives
    ||U^T xi||^2 <= sigma^2 s(lambda), s(lambda) = [log(1/alpha) + (k/2) log(1/(1-2 lambda))] / lambda, w.p. >= 1-alpha.
    lambda is optimised numerically as a deterministic function of (alpha, k); ANY lambda is valid, and lambda = 1/4
    reproduces T3 exactly, so c_t3opt <= c_t3 always."""
    _check(alpha, sigma, k)
    if k == 0:
        return 0.0
    r = minimize_scalar(_chernoff_s, bounds=(1e-9, 0.5 - 1e-9), method="bounded", args=(alpha, k),
                        options={"xatol": 1e-12})
    s = min(_chernoff_s(float(r.x), alpha, k), _chernoff_s(0.25, alpha, k))
    return sigma * math.sqrt(s)


def z_onesided(alpha, sigma, m=1):
    """sigma sqrt(2 log(m/alpha)): one-sided sub-Gaussian quantile with Bonferroni over m directions."""
    _check(alpha, sigma, 0)
    return sigma * math.sqrt(2.0 * math.log(m / alpha))


def exact_ray(W, v, u_norm_ok=True):
    """Algebraic rank-one same-sign test for W = outer(u, v) built by construction (r == 1 ridge).
    Returns True only if every v_k has the same sign (zeros allowed). Never inferred numerically from W."""
    v = np.asarray(v, float)
    return bool(u_norm_ok and (np.all(v >= 0) or np.all(v <= 0)))


class NoiseGeometry:
    """Frozen stochastic term s(a). kind in {'ball_t3','ball_opt','coord','ray'}; chosen before labels."""

    def __init__(self, kind, W, alpha, sigma, k_rank):
        self.kind, self.alpha, self.sigma, self.k = kind, alpha, sigma, int(k_rank)
        K = W.shape[1]
        self.colnorm = np.linalg.norm(W, axis=0)
        if kind == "ball_t3":
            self.c = c_t3(alpha, sigma, self.k)
        elif kind == "ball_opt":
            self.c = c_t3opt(alpha, sigma, self.k)
        elif kind == "coord":
            self.c = z_onesided(alpha, sigma, K)
        elif kind == "ray":
            self.c = z_onesided(alpha, sigma, 1) * (1.0 + 1e-12)   # covers outer-product rounding
        elif kind == "ray2":
            self.c = z_onesided(alpha, sigma, 2) * (1.0 + 1e-12)   # two-sided: Bonferroni over +-u
        else:
            raise ValueError(kind)

    def value(self, a, Wa):
        if self.kind == "coord":
            return self.c * float(self.colnorm @ a)
        return self.c * float(np.linalg.norm(Wa))


def design_points(K, n_rand=64, seed=7031):
    """Fixed simplex design for the feature-only geometry selector (vertices, centroid, Dirichlet(1) points)."""
    rng = np.random.default_rng(seed)
    pts = [np.eye(K)[i] for i in range(K)] + [np.full(K, 1.0 / K)]
    pts += list(rng.dirichlet(np.ones(K), size=n_rand))
    return np.array(pts)


def select_geometry(W, alpha, sigma, k_rank, ray_ok, kinds=("ball_opt", "coord", "ray", "ray2"), rank1=False):
    """A.1 selector: minimise the average stochastic term over the fixed simplex design (features only).
    'ray' needs ray_ok (exact same-sign outer product), 'ray2' needs rank1 (exact outer product, r = 1)."""
    P = design_points(W.shape[1])
    WP = P @ W.T                                     # rows = (W a)^T for each design point
    best, bestv = None, np.inf
    for kind in kinds:
        if (kind == "ray" and not ray_ok) or (kind == "ray2" and not rank1):
            continue
        g = NoiseGeometry(kind, W, alpha, sigma, k_rank)
        v = float(np.mean([g.value(P[i], WP[i]) for i in range(len(P))]))
        if v < bestv - 1e-15:
            best, bestv = g, v
    return best

"""Synthetic generators, exactly as defined in RESEARCH_MASTER_PLAN §20.1.

Every generator takes an explicit numpy Generator so that a (job, config, seed) unit is reproducible
on any machine. RMSE is measured against the noiseless f on fresh draws (10 000 in-support points,
4 000 out-of-support points).
"""
from __future__ import annotations

import numpy as np

D_MIX = 15


def f_mix(X):
    return (3 * X[:, 0] + 2 * np.sin(2 * np.pi * X[:, 1]) + 4 * (X[:, 2] - .5) ** 2
            + 2.5 * np.sin(2 * np.pi * X[:, 3] * X[:, 4])
            + 2 * np.exp(-4 * ((X[:, 5] - .5) ** 2 + (X[:, 6] - .5) ** 2 + (X[:, 7] - .5) ** 2)))


# true additive/interaction components of SYN-MIX (for J2.7 structure recovery)
MIX_COMPONENTS = {"LIN0": (0,), "SHAPE1": (1,), "SHAPE2": (2,), "PAIR34": (3, 4), "LOCAL567": (5, 6, 7)}


def draw_mix(n, rng, shift=None):
    """SYN-MIX inputs. shift=Δ draws the out-of-support set x0 ~ U[1, 1+Δ] (SYN-SHIFT)."""
    X = rng.random((n, D_MIX))
    if shift is not None:
        X[:, 0] = 1 + shift * rng.random(n)
    return X


def syn_mix(n, sigma, rng, shift=0.5, n_in=10_000, n_out=4_000):
    X = draw_mix(n, rng)
    y = f_mix(X) + sigma * rng.normal(size=n)
    Xt = draw_mix(n_in, rng)
    Xe = draw_mix(n_out, rng, shift=shift)
    return dict(X=X, y=y, Xt=Xt, ft=f_mix(Xt), Xe=Xe, fe=f_mix(Xe), sigma=sigma)


def syn_null(n, rng, d=15):
    return rng.random((n, d)), rng.normal(size=n)


def f_redund(X):
    return np.sin(2 * np.pi * X[:, 0]) * np.cos(2 * np.pi * X[:, 1])


def syn_redund(n, rng, sigma=0.3):
    X = rng.random((n, 2))
    return X, f_redund(X) + sigma * rng.normal(size=n)


_G = [lambda x: x, lambda x: np.sin(2 * np.pi * x), lambda x: (x - .5) ** 2,
      lambda x: np.abs(x - .5), lambda x: (x > .5).astype(float)]


def f_add(X):
    return sum(_G[j](X[:, j]) for j in range(5))


def syn_add(n, d, sigma, rng, n_in=10_000):
    X = rng.random((n, d))
    y = f_add(X) + sigma * rng.normal(size=n)
    Xt = rng.random((n_in, d))
    return dict(X=X, y=y, Xt=Xt, ft=f_add(Xt))


def syn_ts(n, snr, rng, N=100, n_test=10_000):
    """Linear teacher-student (Sun et al. 2023): x ~ N(0, I/N), y = w.x + eps, SNR = |w|^2 / sigma^2."""
    w = rng.normal(size=N)
    w *= 1.0 / np.linalg.norm(w)           # |w|^2 = 1
    sigma = np.sqrt(1.0 / snr)
    X = rng.normal(size=(n, N)) / np.sqrt(N)
    Xt = rng.normal(size=(n_test, N)) / np.sqrt(N)
    return dict(X=X, y=X @ w + sigma * rng.normal(size=n), Xt=Xt, ft=Xt @ w, w=w, sigma=sigma)



# ---------------------------------------------------------------- J3.1: adversarial SYN-NULL variants
# (new functions only; the generators above are frozen because other jobs depend on them bitwise)

def syn_null_heavy(n, rng, d=15, df=2.0):
    """SYN-NULL with heavy-tailed residuals: y ~ Student-t(df) independent of X ~ U[0,1]^d (df=2: infinite variance)."""
    return rng.random((n, d)), rng.standard_t(df, size=n)


def syn_null_dup(n, rng, d=15):
    """SYN-NULL with exact duplicate rows: ceil(n/2) i.i.d. null rows, each appearing twice, shuffled.
    EGC's random S/V split then puts ~48% of twin pairs on both sides of the split (S-V row leakage).
    The population of this generator is plain SYN-NULL (fresh unique rows)."""
    m = (n + 1) // 2
    X0, y0 = rng.random((m, d)), rng.normal(size=m)
    idx = rng.permutation(np.repeat(np.arange(m), 2))[:n]
    return X0[idx], y0[idx]


def syn_null_grouped(n, rng, d=15, group_size=20, jitter=0.05, icc=0.5):
    """Grouped (non-i.i.d.) null: rows come in groups of `group_size` that share a location c_g ~ U[0,1]^d
    (rows = c_g + N(0, jitter^2)) and a random effect b_g ~ N(0, icc); y = b_g + N(0, 1 - icc), so Var(y) = 1.
    Marginally y is independent of X (H0 true in the population of fresh groups), but within a sample the
    group effect is predictable from X, and a random S/V split puts members of one group on both sides."""
    G = -(-n // group_size)
    C = rng.random((G, d))
    b = np.sqrt(icc) * rng.normal(size=G)
    g = rng.permutation(np.repeat(np.arange(G), group_size)[:n])
    X = C[g] + jitter * rng.normal(size=(n, d))
    y = b[g] + np.sqrt(1 - icc) * rng.normal(size=n)
    return X, y


# ---------------------------------------------------------------- J3.6: SYN-TS in the Go-CLS convention

def syn_ts_gocls(n, snr, rng, N=100, n_test=10_000):
    """Linear teacher-student in the convention of Sun et al. (2023): x ~ N(0, I/N), teacher entries of unit
    variance (here normalised exactly: |w|^2 = N), so the signal variance Var(w.x) = |w|^2/N = 1 and
    SNR = Var(w.x) / sigma^2 = 1 / sigma^2 is the per-sample SNR of the paper.
    (syn_ts above normalises |w|^2 = 1, which makes the per-sample SNR snr/N.)"""
    w = rng.normal(size=N)
    w *= np.sqrt(N) / np.linalg.norm(w)    # |w|^2 = N  ->  Var(w.x) = 1
    sigma = np.sqrt(1.0 / snr)
    X = rng.normal(size=(n, N)) / np.sqrt(N)
    Xt = rng.normal(size=(n_test, N)) / np.sqrt(N)
    return dict(X=X, y=X @ w + sigma * rng.normal(size=n), Xt=Xt, ft=Xt @ w, w=w, sigma=sigma)


def rmse(p, f):
    return float(np.sqrt(np.mean((np.asarray(p) - np.asarray(f)) ** 2)))

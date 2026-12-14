"""Track E synthetic generators (E1-06/07 end-to-end nulls, E2 positive/negative controls) and base models."""
from __future__ import annotations

import numpy as np

D_FEAT = 7  # x0..x5 ~ U[0,1]; x6 = binary group feature ~ Bernoulli(.3) (pre-declared, used only by E2-05)


def f0(X):
    """Friedman-1 style historical regression function (uses x0..x4)."""
    return (10 * np.sin(np.pi * X[:, 0] * X[:, 1]) + 20 * (X[:, 2] - 0.5) ** 2 + 10 * X[:, 3] + 5 * X[:, 4])


def draw_X(rng, n, x3_max=1.0):
    X = rng.uniform(size=(n, D_FEAT))
    X[:, 3] *= x3_max
    X[:, 6] = (rng.uniform(size=n) < 0.3).astype(float)
    return X


# raw residual structures g*(x); scaled to a registered RMS under the update-regime X law
def _g_raw(kind, X):
    if kind == "const":
        return np.ones(len(X))
    if kind == "linear":
        return X[:, 5]
    if kind == "smooth":
        return np.sin(2 * np.pi * X[:, 5])
    if kind == "pair":
        return (X[:, 4] - 0.5) * (X[:, 5] - 0.5)
    if kind == "group":
        return X[:, 6]
    if kind == "threeway":
        return (X[:, 0] - 0.5) * (X[:, 1] - 0.5) * (X[:, 5] - 0.5)
    if kind in ("none", "extrap"):
        return np.zeros(len(X))
    raise ValueError(kind)


_RMS_CACHE = {}


def g_rms(kind):
    """RMS of the raw structure under the update X law, by a fixed-seed 10^6 Monte Carlo (deterministic constant)."""
    if kind not in _RMS_CACHE:
        X = draw_X(np.random.default_rng(20261214), 1_000_000)
        _RMS_CACHE[kind] = float(np.sqrt(np.mean(_g_raw(kind, X) ** 2)))
    return _RMS_CACHE[kind]


def g_star(kind, X, rms):
    if kind in ("none", "extrap") or rms == 0:
        return np.zeros(len(X))
    return _g_raw(kind, X) * (rms / g_rms(kind))


class OracleF:
    """F = f0 exactly (E1-07 oracle-base null; E2 smoke)."""

    def predict(self, X):
        return f0(np.asarray(X, float))

    def __getstate__(self):
        return {"oracle": "f0"}


def lgb_base(seed):
    import lightgbm as lgb
    return lgb.LGBMRegressor(n_estimators=2000, learning_rate=0.05, num_leaves=31, min_child_samples=20,
                             subsample=1.0, colsample_bytree=1.0, n_jobs=1, deterministic=True,
                             force_row_wise=True, random_state=seed, verbose=-1)


def fit_lgb_on_H(XH, yH, rng):
    """Base F trained on H only; early stopping on an inner 15% split of H (H-only)."""
    import lightgbm as lgb
    n = len(yH)
    perm = rng.permutation(n)
    k = int(0.15 * n)
    va, tr = perm[:k], perm[k:]
    m = lgb_base(int(rng.integers(2 ** 31 - 1)))
    m.fit(XH[tr], yH[tr], eval_X=(XH[va],), eval_y=(yH[va],), callbacks=[lgb.early_stopping(100, verbose=False)])
    return m


def noise(rng, n, kind="gauss", sd=1.0):
    if kind == "gauss":
        return rng.normal(0, sd, n)
    if kind == "t3":
        return sd * rng.standard_t(3, n) / np.sqrt(3.0)
    raise ValueError(kind)


def make_update_data(rng, kind, rms, n, noise_kind="gauss"):
    X = draw_X(rng, n)
    return X, f0(X) + g_star(kind, X, rms) + noise(rng, n, noise_kind)


def make_hist_data(rng, n, kind="standard"):
    if kind == "extrap":                      # E2-08: H sees x3 in [0,.6] only; update regime x3 in [0,1]
        X = draw_X(rng, n, x3_max=0.6)
    else:
        X = draw_X(rng, n)
    return X, f0(X) + noise(rng, n)


def make_perm_null(rng, n):
    """E1-06: X and Y drawn independently (Y = f0(X') + eps with an independent X')."""
    X = draw_X(rng, n)
    Xp = draw_X(rng, n)
    return X, f0(Xp) + noise(rng, n)

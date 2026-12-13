"""Track B synthetic data (B1/B2 S1): y = cos(2u1) + .5 tanh(2u2) + .3 eps, u = x B."""
import numpy as np

REGIMES = ["gauss", "t3", "contam", "corr"]
NS, DS, SEEDS = [512, 1024], [20, 50], [0, 1, 2]


def make(regime, n, d, s, n_test=10_000):
    seed = 95_000_000 + 100_000 * REGIMES.index(regime) + 1000 * d + 10 * NS.index(n) + s
    rng = np.random.default_rng(seed)
    B = np.linalg.qr(rng.standard_normal((d, 2)))[0]
    if regime == "corr":
        Lc = np.linalg.cholesky(.8 ** np.abs(np.subtract.outer(np.arange(d), np.arange(d))))

    def draw(m, rg):
        if regime == "t3": x = rg.standard_t(3, (m, d)) / np.sqrt(3)
        elif regime == "corr": x = rg.standard_normal((m, d)) @ Lc.T
        else: x = rg.standard_normal((m, d))
        u = x @ B
        return x, np.cos(2 * u[:, 0]) + .5 * np.tanh(2 * u[:, 1]) + .3 * rg.standard_normal(m)
    x, y = draw(n, np.random.default_rng(seed + 1)); xt, yt = draw(n_test, np.random.default_rng(seed + 2))
    if regime == "contam":
        rg = np.random.default_rng(seed + 3); k = max(1, int(round(.01 * n))); idx = rg.choice(n, k, replace=False)
        x[idx] = rg.normal(0, 5, (k, d)); y[idx] = y[idx] + 10 * y.std() * rg.choice([-1, 1], k)
    return x, y, xt, yt, B

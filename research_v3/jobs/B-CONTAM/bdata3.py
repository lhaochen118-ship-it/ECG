"""Track B V3 data: y = cos(2u1) + .5 tanh(2u2) + .3 eps, u = x B (same model as research_v2 bdata).
Scenarios (training rows only; test is always clean, Gaussian x, Gaussian noise):
  clean  — no intervention
  yonly  — eta·n rows: y += kappa·sd(y)·(±1); X untouched
  xonly  — eta·n rows: x replaced by N(0, 5²) draws (bad-leverage points); y untouched
  joint  — eta·n rows: both (exactly the research_v2 B1 'contam' recipe, at rate eta)
  t3     — x ~ t3/√3 and noise .3·t3/√3 (no gross replacement); test stays clean Gaussian
"""
import numpy as np

SCEN = ["clean", "t3", "yonly", "xonly", "joint"]
ETAS = {"clean": [0.0], "t3": [0.0], "yonly": [.01, .05], "xonly": [.01, .05], "joint": [.01, .05]}
KAPPA = 10.0


def cells():
    return [(sc, eta) for sc in SCEN for eta in ETAS[sc]]


def make(sc, eta, n, d, s, n_test=10_000):
    seed = 96_000_000 + 100_000 * SCEN.index(sc) + 10_000 * int(round(eta * 100)) + 100 * d + 10 * (n > 600) + s
    rng = np.random.default_rng(seed)
    B = np.linalg.qr(rng.standard_normal((d, 2)))[0]

    def draw(m, rg, heavy):
        x = rg.standard_t(3, (m, d)) / np.sqrt(3) if heavy else rg.standard_normal((m, d))
        e = rg.standard_t(3, m) / np.sqrt(3) if heavy else rg.standard_normal(m)
        u = x @ B
        return x, np.cos(2 * u[:, 0]) + .5 * np.tanh(2 * u[:, 1]) + .3 * e
    x, y = draw(n, np.random.default_rng(seed + 1), sc == "t3")
    xt, yt = draw(n_test, np.random.default_rng(seed + 2), False)
    idx = np.array([], int)
    if sc in ("yonly", "xonly", "joint"):
        rg = np.random.default_rng(seed + 3); k = max(1, int(round(eta * n))); idx = np.sort(rg.choice(n, k, replace=False))
        xr, sg = rg.normal(0, 5, (k, d)), rg.choice([-1, 1], k)   # drawn for every scenario: same rows/values across sc
        if sc in ("xonly", "joint"): x[idx] = xr
        if sc in ("yonly", "joint"): y[idx] = y[idx] + KAPPA * y.std() * sg
    return x, y, xt, yt, B, idx

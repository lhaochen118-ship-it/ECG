"""M1-ms with one-factor switches for B2-M1-MECHANISM. With defaults (restarts=5, ranks=(1,2,4), early_stop=True,
loss='mse') m1ms_x equals research_v2.lib.mim.m1ms (checked in research_v3/tests/test_b.py)."""
import numpy as np
from research_v2.lib import mim
D = mim.D


def torch_fit_x(x, y, seed, r, lam=1e-3, steps=2000, loss="mse", delta=None, early_stop=True):
    """mim.torch_fit (full batch, CPU) with early_stop=False: no break, final weights instead of best-validation."""
    if early_stop:
        return mim.torch_fit(x, y, seed, r, lam=lam, steps=steps, loss=loss, delta=delta)
    import torch
    torch.manual_seed(seed); torch.set_num_threads(1)
    tr, va = D._split(len(y), seed)
    X = torch.tensor(x, dtype=torch.float64); Y = torch.tensor(y, dtype=torch.float64)
    d = x.shape[1]; act = torch.nn.SiLU
    B0 = np.linalg.qr(np.random.default_rng(seed + 33 + r).standard_normal((d, r)))[0]
    Bp = torch.tensor(B0, dtype=torch.float64).requires_grad_(True)
    head = torch.nn.Sequential(torch.nn.Linear(r, 64), act(), torch.nn.Linear(64, 64), act(), torch.nn.Linear(64, 1)).double()
    params = list(head.parameters()) + [Bp]
    fwd = lambda Z: head(Z @ Bp).squeeze(-1)
    opt = torch.optim.Adam(params, lr=3e-3)
    lossf = (lambda o, t: ((o - t) ** 2).mean()) if loss == "mse" else (lambda o, t: mim._huber(o, t, delta))
    Xtr, Ytr = X[torch.tensor(tr)], Y[torch.tensor(tr)]
    for it in range(steps):
        opt.zero_grad(); L = lossf(fwd(Xtr), Ytr)
        if lam > 0: L = L + lam * Bp.norm(dim=1).sum()
        L.backward(); opt.step()
    with torch.no_grad(): v = float(lossf(fwd(X[torch.tensor(va)]), Y[torch.tensor(va)]))
    head.eval()

    def predict(xq):
        with torch.no_grad(): return fwd(torch.tensor(xq, dtype=torch.float64)).numpy()
    return predict, (v if np.isfinite(v) else np.inf), Bp.detach().numpy().copy()


def m1ms_x(x, y, s, restarts=5, ranks=(1, 2, 4), early_stop=True, loss="mse"):
    kw = {}
    if loss == "huber":
        _, mad = mim._mad(y); kw = dict(loss="huber", delta=float(1.345 * max(mad, 1e-12)))
    split0 = D._split
    D._split = lambda m, seed, frac=.15: split0(m, s, frac)
    try:
        best = None
        for k in range(restarts):
            for r in ranks:
                pr, v, B = torch_fit_x(x, y, s + 100_000 * k, r, early_stop=early_stop, **kw)
                if best is None or v < best[1]: best = (pr, v, B, r)
    finally:
        D._split = split0
    return best

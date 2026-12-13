"""Track B: M1-ms (D04-D/D04-C frozen learner) and four single-change robust variants (Blueprint V2.1 sec. 5).

R0  M1-ms unchanged: research_v1 D04-S torch_fit / fit_m1 via D04-C m1ms (5 restarts, common inner split, ranks 1,2,4)
R1  median/MAD scaling of every input column (fit on training rows) + clipping at +-5 robust z, then R0
R2  Huber target loss (delta = 1.345 * 1.4826 * MAD(y_train)) for training AND early stopping; else R0
R3  robust covariance whitening (MinCovDet on <= 2000 training rows, sklearn, seeded), then R0
R4  Stiefel retraction (QR re-orthonormalisation of B after every Adam step) + spectral-norm control (projection of
    every head weight onto ||W||_2 <= 4 after each step)
Training is full batch (as R0) with the owner's batch-size fallback (research_v2/lib/bsfallback.py): a smaller batch
is used only after an out-of-memory error, and the chosen size is returned.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT, ROOT / "research_v1/jobs/D04-S", ROOT / "research_v1/jobs/D04-D", ROOT / "research_v1/jobs/D04-C"):
    sys.path.insert(0, str(p))
import sim_d04 as D        # noqa: E402  locked D04-S code
from research_v2.lib import bsfallback as BF  # noqa: E402

CLIP = 5.0
SPEC = 4.0   # S0 (13-12): spectral_norm (=1) made the head 1-Lipschitz and unable to fit cos(2u); cap at 4 instead


def _huber(o, t, delta):
    import torch
    return torch.nn.functional.huber_loss(o, t, delta=delta)


def torch_fit(x, y, seed, r, lam=1e-3, steps=2000, loss="mse", delta=None, retract=False, specnorm=False,
              device="cpu", batch_size=None):
    """Copy of D04-S torch_fit(kind='smi', clf=False) with optional Huber loss / retraction / spectral norm /
    minibatches. With defaults it is bit-identical to D04-S (checked in research_v2/tests/test_mim.py)."""
    import torch
    torch.manual_seed(seed); torch.set_num_threads(1)
    tr, va = D._split(len(y), seed)
    dev = torch.device(device)
    X = torch.tensor(x, dtype=torch.float64, device=dev); Y = torch.tensor(y, dtype=torch.float64, device=dev)
    d = x.shape[1]; act = torch.nn.SiLU
    B0 = np.linalg.qr(np.random.default_rng(seed + 33 + r).standard_normal((d, r)))[0]
    Bp = torch.tensor(B0, dtype=torch.float64, device=dev).requires_grad_(True)
    l1, l2, l3 = torch.nn.Linear(r, 64), torch.nn.Linear(64, 64), torch.nn.Linear(64, 1)
    head = torch.nn.Sequential(l1, act(), l2, act(), l3).double().to(dev)
    params = list(head.parameters()) + [Bp]
    fwd = lambda Z: head(Z @ Bp).squeeze(-1)
    opt = torch.optim.Adam(params, lr=3e-3)
    lossf = (lambda o, t: ((o - t) ** 2).mean()) if loss == "mse" else (lambda o, t: _huber(o, t, delta))
    trm, vam = torch.tensor(tr, device=dev), torch.tensor(va, device=dev)
    Xtr, Ytr = X[trm], Y[trm]; ntr = len(Ytr)
    bs = ntr if batch_size is None else min(batch_size, ntr)
    perm_rng = np.random.default_rng(seed + 991)
    best, best_state, bad = np.inf, None, 0
    order, pos = None, ntr
    for it in range(steps):
        opt.zero_grad()
        if bs >= ntr:
            L = lossf(fwd(Xtr), Ytr)
        else:
            if pos + bs > ntr: order, pos = torch.tensor(perm_rng.permutation(ntr), device=dev), 0
            idx = order[pos:pos + bs]; pos += bs
            L = lossf(fwd(Xtr[idx]), Ytr[idx])
        if lam > 0: L = L + lam * Bp.norm(dim=1).sum()
        L.backward(); opt.step()
        if retract:
            with torch.no_grad(): Bp.copy_(torch.linalg.qr(Bp)[0])
        if specnorm:                # spectral-norm control: project every head weight onto {||W||_2 <= SPEC}
            with torch.no_grad():
                for lyr in (l1, l2, l3):
                    sv = torch.linalg.matrix_norm(lyr.weight, 2)
                    if sv > SPEC: lyr.weight.mul_(SPEC / sv)
        if it % 10 == 0:
            with torch.no_grad():
                v = float(lossf(fwd(X[vam]), Y[vam]))
            if v < best - 1e-7:
                best, bad = v, 0
                best_state = [p.detach().clone() for p in params]
            else:
                bad += 10
                if bad >= 200 and it >= 500: break
    if best_state is None:          # validation loss never finite (divergence)
        best_state = [p.detach().clone() for p in params]
    with torch.no_grad():
        for p, s in zip(params, best_state): p.copy_(s)
    head.eval()

    def predict(xq):
        with torch.no_grad():
            return fwd(torch.tensor(xq, dtype=torch.float64, device=dev)).cpu().numpy()
    return predict, best, Bp.detach().cpu().numpy().copy()


def fit_m1(x, y, seed, ranks=(1, 2, 4), **kw):
    best = None
    for r in ranks:
        pr, v, B = torch_fit(x, y, seed, r, **kw)
        if best is None or v < best[1]: best = (pr, v, B, r)
    return best


def m1ms(x, y, s, device="cpu", **kw):
    """5 restarts with the common inner split (seed s), rank by validation loss — D04-D/D04-C M1-ms.
    Batch-size fallback wraps the whole fit; returns (predict, val, B, rank, batch_size, attempts)."""
    split0 = D._split
    D._split = lambda m, seed, frac=.15: split0(m, s, frac)
    try:
        def train(bs):
            best = None
            for k in range(5):
                res = fit_m1(x, y, s + 100_000 * k, device=device, batch_size=None if bs >= len(y) else bs, **kw)
                if best is None or res[1] < best[1]: best = res
            return best
        res, bs, tried = BF.run_with_fallback(train, len(y))
    finally:
        D._split = split0
    return (*res, bs, tried)


# ------------------------------------------------------------------ variants
def _mad(a, axis=0):
    med = np.median(a, axis=axis)
    return med, 1.4826 * np.median(np.abs(a - med), axis=axis)


def fit_variant(variant, x, y, s, device="cpu"):
    """Returns dict(predict, B (in ORIGINAL x coordinates), rank, val, batch_size, attempts, info)."""
    info = {}
    if variant in ("R0", "R2", "R4"):
        kw = {}
        if variant == "R2":
            _, mad = _mad(y); kw = dict(loss="huber", delta=float(1.345 * max(mad, 1e-12)))
            info["huber_delta"] = kw["delta"]
        if variant == "R4": kw = dict(retract=True, specnorm=True)
        pr, v, B, rk, bs, tried = m1ms(x, y, s, device=device, **kw)
        return dict(predict=pr, B=B, rank=rk, val=v, batch_size=bs, attempts=tried, info=info)
    if variant == "R1":
        med, mad = _mad(x); mad = np.where(mad > 1e-12, mad, x.std(0) + 1e-12)
        tf = lambda q: np.clip((q - med) / mad, -CLIP, CLIP)
        info["clip_frac"] = float((np.abs((x - med) / mad) > CLIP).mean())
        pr, v, B, rk, bs, tried = m1ms(tf(x), y, s, device=device)
        return dict(predict=lambda q: pr(tf(q)), B=B / mad[:, None], rank=rk, val=v, batch_size=bs, attempts=tried, info=info)
    if variant == "R3":
        from sklearn.covariance import MinCovDet
        rng = np.random.default_rng(s + 4242)
        sub = x if len(x) <= 2000 else x[rng.choice(len(x), 2000, replace=False)]
        mcd = MinCovDet(random_state=int(s) % (2 ** 31 - 1)).fit(sub)
        w, V = np.linalg.eigh(mcd.covariance_ + 1e-8 * np.eye(x.shape[1]))
        W = V @ np.diag(w ** -.5) @ V.T; loc = mcd.location_
        tf = lambda q: (q - loc) @ W
        pr, v, B, rk, bs, tried = m1ms(tf(x), y, s, device=device)
        return dict(predict=lambda q: pr(tf(q)), B=W @ B, rank=rk, val=v, batch_size=bs, attempts=tried, info=info)
    raise ValueError(variant)

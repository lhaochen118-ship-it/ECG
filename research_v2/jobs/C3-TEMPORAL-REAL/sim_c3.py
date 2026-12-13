"""C3-TEMPORAL-REAL (protocol.md). python sim_c3.py -> raw/c3.jsonl"""
import json, sys, time
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "research_v1/jobs/D04-S")); sys.path.insert(0, str(HERE.parent / "C2-MIXING-THEORY"))
from research_v2.lib import eproc as E
TASKS = {"electricity_nsw": 48, "wind_ireland": 7, "bike_sharing_dc": 24, "online_news": 50}
R = 500


def per_unit(loss, b):
    nu = len(loss) // b
    return loss[:nu * b].reshape(nu, b).mean(1)


def route2(Z, rho):
    eps = np.concatenate([np.zeros((Z.shape[0], 1)), max(rho, 0) * np.maximum(Z[:, :-1], 0)], 1)
    lw = np.cumsum(np.log1p(E.GRID[None, None] * Z[..., None]) - np.log1p(E.GRID[None, None] * eps[..., None]), 1)
    m = lw.max(2, keepdims=True); lm = (m + np.log(np.mean(np.exp(lw - m), 2, keepdims=True)))[..., 0]
    cross = lm >= np.log(20); return E._first(cross)


def route1(Z, rho, b=5):
    T = Z.shape[1]; beta = lambda g: abs(rho) ** g / 2; g = 1
    while (T + g) // (b + g) > 1 and ((T + g) // (b + g) - 1) * beta(g) > .025 and g < 200: g += 1
    J = (T + g) // (b + g); st = [j * (b + g) for j in range(J)]
    Y = np.stack([Z[:, s:s + b].mean(1) for s in st], 1)
    rj, sp = E.grid(Y, .025); return rj, np.array(st)[np.minimum(sp, J) - 1] + b, g, 1 - J * b / T


def block(Z, b=5):
    R_, T = Z.shape; nb = T // b; Y = Z[:, :nb * b].reshape(R_, nb, b).mean(2)[:, ::2]
    rj, sp = E.grid(Y); return rj, np.minimum(sp, Y.shape[1]) * 2 * b


def run(slug, b):
    import sim_d04 as D
    from research_v1.lib import models, tasks
    X, y, meta = tasks.load(slug)
    order = np.argsort(meta["time"], kind="stable"); n = len(y)
    iT, iD, iV = order[:int(.4 * n)], order[int(.4 * n):int(.6 * n)], order[int(.6 * n):]
    clf = meta["task_type"] == "binary"
    if clf:
        yy = y.astype(float)                      # tasks.load already maps the positive class to 1
    else:
        mu, sd = float(np.mean(y[iT].astype(float))), float(np.std(y[iT].astype(float))) or 1.0
        yy = (y.astype(float) - mu) / sd

    def fit(idx):
        prep = models.NumericPrep().fit(X.iloc[idx]); f = D.fit_lgb(prep.transform(X.iloc[idx]), yy[idx], clf, 0)
        return lambda ii: f(prep.transform(X.iloc[ii]))
    inc, cand = fit(iT), fit(np.concatenate([iT, iD]))
    L = 1.0 if clf else 9.0
    loss = lambda p, ii: np.minimum((p - yy[ii]) ** 2, L)
    lD = per_unit(loss(inc(iD), iD), b); rho = float(np.corrcoef(lD[:-1], lD[1:])[0, 1])
    Zr = per_unit((loss(inc(iV), iV) - loss(cand(iV), iV)) / L, b)
    T = len(Zr); out = dict(task=slug, unit_rows=b, units_V=T, rho_hat_D=rho, mean_Z=float(Zr.mean()), sd_Z=float(Zr.std()),
                            rho_Z_V=float(np.corrcoef(Zr[:-1], Zr[1:])[0, 1]))
    real = {}
    for nm, fn in (("D10", lambda Z: E.grid(Z)), ("block", block), ("route2", lambda Z: route2(Z, rho)), ("route1", lambda Z: route1(Z, rho)[:2])):
        rj, sp = fn(Zr[None]); real[nm] = dict(reject=bool(rj[0]), stop=int(sp[0]))
    out["real"] = real
    rng = np.random.default_rng(7_000_000 + sum(map(ord, slug)))
    orig = rng.integers(0, T, R); idx = (orig[:, None] + np.arange(T)[None]) % T
    Zc = (Zr - Zr.mean())[idx]; delta = .2 * Zr.std()
    for kind, Z in (("null", Zc), ("power", np.clip(Zc + delta, -1, 1))):
        res = {}
        for nm in ("D10", "block", "route2", "route1"):
            if nm == "D10": rj, sp = E.grid(Z)
            elif nm == "block": rj, sp = block(Z)
            elif nm == "route2": rj, sp = route2(Z, rho)
            else: rj, sp, g, disc = route1(Z, rho); out["route1_gap"], out["route1_discarded"] = g, disc
            res[nm] = dict(rej=int(rj.sum()), median_stop=float(np.median(np.where(rj, sp, T + 1))))
        out[kind] = res
    return out


if __name__ == "__main__":
    f = open(HERE / "raw/c3.jsonl", "w")
    for slug, b in TASKS.items():
        t0 = time.time(); r = run(slug, b); r["secs"] = round(time.time() - t0, 1)
        f.write(json.dumps(r) + "\n"); f.flush(); print(json.dumps(r)[:600], flush=True)

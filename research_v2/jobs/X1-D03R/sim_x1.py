"""X1-D03R: regression-only ARD memory geometry with a scalable gradient-based length-scale fit (protocol.md).
Usage: python sim_x1.py {smoke,dev} [--workers 4]"""
import argparse, importlib.util, json, os, sys, time, traceback, tracemalloc, warnings
from multiprocessing import get_context
from pathlib import Path
import numpy as np

warnings.filterwarnings("ignore")
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(ROOT))
_s = importlib.util.spec_from_file_location("d03", ROOT / "research_v1/jobs/D03-S/sim_d03.py")
d03 = importlib.util.module_from_spec(_s); _s.loader.exec_module(d03)

DEV = ["moneyball", "bike_sharing_dc", "diamonds", "wind_ireland"]
NS = [500, 5000]
ARMS = ["B0", "M1", "M2", "LGB"]
M_SUB, STEPS, LR = 1500, 100, 0.05


def real(slug, rep, ntr):
    from research_v1.lib import tasks
    X, y, meta = tasks.load(slug)
    _, tr, te = [s for s in tasks.splits(meta, y) if s[0] == rep][0]
    rng = np.random.default_rng(71_000_000 + 1000 * DEV.index(slug) + 10 * rep + (ntr > 1000))
    tr = np.sort(rng.choice(tr, min(ntr, len(tr)), replace=False)); te = np.sort(rng.choice(te, min(2000, len(te)), replace=False))
    assert meta["task_type"] == "regression"
    return X, np.asarray(y, float), tr, te


def ard_grad(Z, y, rng, m=M_SUB, steps=STEPS, lr=LR):
    """ARD length scales by exact GP marginal likelihood on an m-row subsample, Adam on log-parameters (float64)."""
    import torch
    torch.set_num_threads(1); torch.manual_seed(0)
    i = rng.choice(len(Z), min(m, len(Z)), replace=False)
    Zs = torch.tensor(Z[i]); ys = torch.tensor((y[i] - y[i].mean()) / (y[i].std() + 1e-12))
    d = Z.shape[1]; n = len(i)
    lls = torch.full((d,), 0.5 * np.log(d), dtype=torch.float64, requires_grad=True)
    lsf = torch.zeros((), dtype=torch.float64, requires_grad=True)
    lsn = torch.tensor(np.log(0.1), dtype=torch.float64, requires_grad=True)
    opt = torch.optim.Adam([lls, lsf, lsn], lr=lr); best = (np.inf, None)
    for _ in range(steps):
        opt.zero_grad()
        A = Zs / torch.exp(lls); sq = (A * A).sum(1)
        D2 = torch.clamp(sq[:, None] + sq[None, :] - 2 * A @ A.T, min=0)
        K = torch.exp(lsf) * torch.exp(-0.5 * D2) + (torch.exp(lsn) + 1e-6) * torch.eye(n, dtype=torch.float64)
        L = torch.linalg.cholesky(K); a = torch.cholesky_solve(ys[:, None], L)
        nll = 0.5 * (ys[:, None] * a).sum() + torch.log(torch.diagonal(L)).sum()
        if nll.item() < best[0]: best = (nll.item(), torch.exp(lls).detach().numpy().copy())
        nll.backward(); opt.step()
        with torch.no_grad(): lls.clamp_(np.log(1e-2), np.log(1e3)); lsn.clamp_(np.log(1e-4), np.log(10.0))
    return best[1]


def m2(Zt, yt, Zq, rng):
    mu, sd = Zt.mean(0), Zt.std(0) + 1e-12; Zt, Zq = (Zt - mu) / sd, (Zq - mu) / sd
    ls = ard_grad(Zt, yt, rng); A, B = Zt / ls, Zq / ls
    alpha, m0, _ = d03.krr(np.exp(-0.5 * d03.sqd(A, A)), yt)
    return m0 + np.exp(-0.5 * d03.sqd(B, A)) @ alpha, ls


def run(unit):
    name, rep, ntr = unit
    from research_v1.lib import models
    X, y, tr, te = real(name, rep, ntr)
    Xt, Xq, yt, yq = X.iloc[tr].reset_index(drop=True), X.iloc[te].reset_index(drop=True), y[tr], y[te]
    prep = models.NumericPrep().fit(Xt); Zt, Zq = prep.transform(Xt), prep.transform(Xq)
    out = {"task_id": name, "rep": rep, "n_train": len(tr), "n_test": len(te), "d_prep": int(Zt.shape[1])}
    for arm in ARMS:
        rng = np.random.default_rng(99_000_000 + rep); tracemalloc.start(); t0 = time.time(); extra = {}
        if arm == "B0": p = d03.b0(Zt, yt, Zq)
        elif arm == "LGB": p = d03.lgb_fit("regression", Xt, yt, Xq, rep)
        elif arm == "M1": p, ls = d03.m1(Zt, yt, Zq, rng); extra["ls_med"] = float(np.median(ls))
        else: p, ls = m2(Zt, yt, Zq, rng); extra["ls_med"] = float(np.median(ls)); extra["ls_min"] = float(ls.min())
        dt = time.time() - t0; peak = tracemalloc.get_traced_memory()[1] / 2 ** 20; tracemalloc.stop()
        out[arm] = dict(loss=d03.loss("regression", yq, p), time_s=dt, peak_mb=peak, **extra)
    out["status"] = "ROW"; return out


def units(phase):
    if phase == "smoke": return [("moneyball", 0, 500)]
    return [(t, r, n) for t in DEV for n in NS for r in range(3)]


def safe(u):
    t0 = time.time()
    try: r = run(u)
    except Exception as e:
        r = {"status": "IMPLEMENTATION_FAILURE", "error": repr(e), "traceback": traceback.format_exc()[-1500:]}
    r["wall_s"] = time.time() - t0; r["unit"] = list(u); return r


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("phase", choices=["smoke", "dev"])
    ap.add_argument("--workers", type=int, default=4); a = ap.parse_args()
    outp = HERE / "raw" / f"{a.phase}.jsonl"; outp.parent.mkdir(exist_ok=True)
    done = {tuple(json.loads(l)["unit"]) for l in open(outp)} if outp.exists() else set()
    U = sorted([u for u in units(a.phase) if u not in done], key=lambda u: -u[2])
    with get_context("spawn").Pool(a.workers) as P, open(outp, "a") as f:
        for r in P.imap_unordered(safe, U):
            f.write(json.dumps(r) + "\n"); f.flush()
            print(r["unit"], r["status"], {k: round(v["loss"], 4) for k, v in r.items() if isinstance(v, dict)},
                  r.get("error", "")[:200], f"{r['wall_s']:.0f}s", flush=True)


if __name__ == "__main__":
    main()

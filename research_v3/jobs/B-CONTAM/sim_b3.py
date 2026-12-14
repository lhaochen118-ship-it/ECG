"""Track B V3 runner. b1: B1-RESPONSE-CONTAM S1; b2: B2-M1-MECHANISM; smoke.
python sim_b3.py {smoke,b1,b2} [--workers 4] [--out DIR] [--shard i/k]"""
import argparse, json, os, signal, sys, time, warnings
from pathlib import Path
import numpy as np
warnings.filterwarnings("ignore")
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(HERE))
import bdata3  # noqa: E402

B1_ARMS = ["R0", "R2", "SMAVE", "RMAVE", "MLP-OPG", "LGB"]
B2_ARMS = ["R0x", "ONE_RESTART", "RANK2_FIXED", "NO_EARLY_STOP", "HUBER"]
B2_CELLS = [("yonly", .05), ("joint", .05)]
NS, DS = [512, 1024], [20, 50]
CAP = 900


class Timeout(Exception): pass


def _alarm(*_): raise Timeout()


def run(u):
    sc, eta, n, d, s, arm = u
    signal.signal(signal.SIGALRM, _alarm); signal.alarm(CAP)
    try:
        return _run(sc, eta, n, d, s, arm)
    except Timeout:
        return dict(status="TIMEOUT")
    finally:
        signal.alarm(0)


def _run(sc, eta, n, d, s, arm):
    from research_v2.lib import mim
    import mimx
    D = mim.D
    sys.path.insert(0, str(ROOT / "research_v1/jobs/D04-D")); import sim_d04d as DD
    x, y, xt, yt, B, idx = bdata3.make(sc, eta, n, d, s)
    out = dict(scen=sc, eta=eta, n=n, d=d, seed=s, arm=arm, n_contam=int(len(idx))); t0 = time.time(); Bh = None
    if arm in ("R0", "R2"):
        o = mim.fit_variant(arm, x, y, s); pred, Bh = o["predict"], o["B"]; out.update(rank=o["rank"], batch_size=o["batch_size"])
    elif arm in B2_ARMS:
        kw = dict(R0x={}, ONE_RESTART=dict(restarts=1), RANK2_FIXED=dict(ranks=(2,)), NO_EARLY_STOP=dict(early_stop=False),
                  HUBER=dict(loss="huber"))[arm]
        pred, v, Bh, rk = mimx.m1ms_x(x, y, s, **kw); out["rank"] = rk
    elif arm == "LGB": pred = D.fit_lgb(x, y, False, s)
    else:
        from research_v2.lib import sdr
        if arm == "MLP-OPG": Bh, _ = DD.mlp_opg(x, y, 2, s)
        elif arm == "RMAVE": Bh = sdr.mave(x, y, 2, seed=s, refined=True)
        else: Bh = sdr.smave(x, y, 2, seed=s)
        pred = DD.head_on(x, y, Bh, s)
    out["fit_s"] = time.time() - t0
    p = np.asarray(pred(xt), float); e = p - yt; fin = bool(np.all(np.isfinite(p)))
    hd = .3 * 1.345; ae = np.abs(e)
    mse = float(np.mean(e ** 2)) if fin else float("nan")
    out.update(mse=mse, mae=float(np.mean(ae)) if fin else float("nan"),
               huber=float(np.mean(np.where(ae <= hd, .5 * e ** 2, hd * (ae - .5 * hd)))) if fin else float("nan"),
               var_test=float(np.var(yt)), divergent=bool((not fin) or mse > 10 * np.var(yt)))
    if Bh is not None:
        Q = np.linalg.qr(Bh)[0]; out["capture"] = float(np.linalg.norm(Q.T @ B) ** 2 / 2); out["est_rank"] = int(Q.shape[1])
    return out


def units(phase):
    if phase == "smoke":
        return [("yonly", .05, 512, 20, 0, a) for a in B1_ARMS] + [("joint", .05, 512, 20, 0, a) for a in ("ONE_RESTART", "NO_EARLY_STOP")]
    if phase == "b1":
        U = [(sc, eta, n, d, s, a) for sc, eta in bdata3.cells() for n in NS for d in DS for s in (0, 1, 2) for a in B1_ARMS]
    else:
        U = [(sc, eta, n, d, s, a) for sc, eta in B2_CELLS for n in NS for d in DS for s in range(5) for a in B2_ARMS]
    return sorted(U, key=lambda u: (-u[2] * u[3], u))


def main():
    from research_v3.lib.common import run_pool, provenance
    ap = argparse.ArgumentParser(); ap.add_argument("phase", choices=["smoke", "b1", "b2"])
    ap.add_argument("--workers", type=int, default=4); ap.add_argument("--out", default=str(HERE / "raw"))
    ap.add_argument("--shard", default="0/1"); a = ap.parse_args()
    i, k = map(int, a.shard.split("/")); U = units(a.phase)[i::k]
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / f"prov_{a.phase}_{i}.json").write_text(json.dumps(provenance()))
    sys.exit(2 if run_pool(run, U, out / f"{a.phase}_{i}.jsonl", a.workers, fresh=False) else 0)


if __name__ == "__main__":
    main()

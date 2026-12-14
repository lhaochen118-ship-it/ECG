"""Track B S1 runner (B1 variants R0-R4 and B2 baselines on the same cells).
python sim_b.py {b1,b2,smoke} [--workers N] [--out DIR]"""
import argparse, json, resource, signal, sys, time, traceback, warnings
from multiprocessing import get_context
from pathlib import Path
import numpy as np
warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(HERE))
import bdata  # noqa: E402

B1_ARMS = ["R0", "R1", "R2", "R3", "R4"]
B2_ARMS = ["MAVE", "RMAVE", "SMAVE", "MLP-OPG", "LGB"]
CAP = 600


class Timeout(Exception): pass


def _alarm(*_): raise Timeout()


def run(regime, n, d, s, arm):
    from research_v2.lib import mim
    D = mim.D
    sys.path.insert(0, str(ROOT / "research_v1/jobs/D04-D")); import sim_d04d as DD
    x, y, xt, yt, B = bdata.make(regime, n, d, s)
    out = dict(regime=regime, n=n, d=d, seed=s, arm=arm); t0 = time.time(); Bh = None
    if arm in B1_ARMS:
        o = mim.fit_variant(arm, x, y, s); pred, Bh = o["predict"], o["B"]
        out.update(rank=o["rank"], batch_size=o["batch_size"], bs_attempts=o["attempts"], info=o["info"])
    elif arm == "LGB": pred = D.fit_lgb(x, y, False, s)
    else:
        from research_v2.lib import sdr
        if arm == "MLP-OPG": Bh, _ = DD.mlp_opg(x, y, 2, s)
        elif arm == "MAVE": Bh = sdr.mave(x, y, 2, seed=s)
        elif arm == "RMAVE": Bh = sdr.mave(x, y, 2, seed=s, refined=True)
        else: Bh = sdr.smave(x, y, 2, seed=s)
        out["sdr_info"] = dict(getattr(sdr, "LAST_INFO", {})) if arm != "MLP-OPG" else {}
        pred = DD.head_on(x, y, Bh, s)
    out["fit_s"] = time.time() - t0
    p = np.asarray(pred(xt), float); e = p - yt
    fin = bool(np.all(np.isfinite(p)))
    mse = float(np.mean(e ** 2)) if fin else float("nan")
    hd = .3 * 1.345; ae = np.abs(e)
    out.update(mse=mse, mae=float(np.mean(ae)) if fin else float("nan"),
               huber=float(np.mean(np.where(ae <= hd, .5 * e ** 2, hd * (ae - .5 * hd)))) if fin else float("nan"),
               var_test=float(np.var(yt)), divergent=bool((not fin) or mse > 10 * np.var(yt)))
    if Bh is not None:
        Q = np.linalg.qr(Bh)[0]; out["capture"] = float(np.linalg.norm(Q.T @ B) ** 2 / 2); out["est_rank"] = int(Q.shape[1])
    return out


def unit(u):
    t0 = time.time(); signal.signal(signal.SIGALRM, _alarm); signal.alarm(CAP)
    try:
        r = run(*u); r["status"] = "ROW"
    except Timeout:
        r = dict(status="TIMEOUT")
    except Exception as e:
        r = dict(status="IMPLEMENTATION_FAILURE", error=repr(e), traceback=traceback.format_exc()[-1500:])
    finally:
        signal.alarm(0)
    r["unit"] = list(u); r["wall_s"] = round(time.time() - t0, 2)
    r["maxrss_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)
    return r


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("phase", choices=["smoke", "b1", "b2"])
    ap.add_argument("--workers", type=int, default=4); ap.add_argument("--out", default=None); a = ap.parse_args()
    arms = B1_ARMS if a.phase == "b1" else B2_ARMS if a.phase == "b2" else B1_ARMS + B2_ARMS
    if a.phase == "smoke":
        U = [("contam", 512, 20, 0, arm) for arm in arms]
    else:
        U = [(g, n, d, s, arm) for g in bdata.REGIMES for n in bdata.NS for d in bdata.DS for s in bdata.SEEDS for arm in arms]
        U.sort(key=lambda u: -u[1] * u[2])
    outdir = Path(a.out) if a.out else (HERE / "raw" if a.phase != "b2" else HERE.parent / "B2-STRONG-SDR-BASELINES/raw")
    out = outdir / f"{a.phase}.jsonl"; out.parent.mkdir(parents=True, exist_ok=True)
    done = {tuple(json.loads(l)["unit"]) for l in open(out)} if out.exists() else set()
    U = [u for u in U if tuple(u) not in done]
    print(a.phase, len(U), "units", flush=True)
    with get_context("fork").Pool(a.workers, maxtasksperchild=4) as P, open(out, "a") as f:
        for i, r in enumerate(P.imap_unordered(unit, U)):
            f.write(json.dumps(r) + "\n"); f.flush()
            print(i, r["unit"], r["status"], r.get("mse"), r["wall_s"], flush=True)


if __name__ == "__main__":
    main()

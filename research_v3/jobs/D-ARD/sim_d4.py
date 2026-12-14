"""D4-ARD-FRESH-DEV runner: frozen M2_800_50 vs B0, M1, LGB on 3 untouched regression tasks, 5 fresh split seeds.
python sim_d4.py {smoke,s1} [--workers 4] [--out DIR] [--shard i/k]"""
import argparse, json, os, sys, time, tracemalloc, warnings
from pathlib import Path
import numpy as np
warnings.filterwarnings("ignore")
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(HERE))
import sim_d as SD  # noqa: E402  (M2, warm-up, d03 arms)
TASKS = ["house_prices_ames", "employee_salaries", "qsar_tid_11"]   # chosen on metadata only (protocol.md)
SIZES = [500, 2000, 5000]
BASE = 75_000_000
M1_CAP = 300   # s; sklearn GP-ARD (M1) needs > 11 min on house_prices_ames n=500 (d=307) — measured before lock


class _Timeout(Exception): pass


def _alarm(*_): raise _Timeout()


def split(slug, rep, n_rows):
    rng = np.random.default_rng(BASE + 1000 * TASKS.index(slug) + rep)
    perm = rng.permutation(n_rows); k = int(round(.2 * n_rows))
    return np.sort(perm[k:]), np.sort(perm[:k][:2000])


def sizes(slug):
    from research_v1.lib import tasks
    n = tasks.load(slug)[2]["n"]; avail = n - int(round(.2 * n))
    return sorted({min(s, avail) for s in SIZES})


def run(u):
    from research_v1.lib import tasks, models
    slug, rep, ntr = u
    SD.warmup()
    X, y, meta = tasks.load(slug); y = np.asarray(y, float)
    tr, te = split(slug, rep, len(y))
    tr = np.sort(np.random.default_rng(BASE + 500 + 1000 * TASKS.index(slug) + 10 * rep + ntr).choice(tr, ntr, replace=False))
    Xt, Xq, yt, yq = X.iloc[tr].reset_index(drop=True), X.iloc[te].reset_index(drop=True), y[tr], y[te]
    prep = models.NumericPrep().fit(Xt); Zt, Zq = prep.transform(Xt), prep.transform(Xq)
    metric = meta["primary_metric"]
    out = {"task_id": slug, "rep": rep, "n_train": len(tr), "n_test": len(te), "d_prep": int(Zt.shape[1]), "metric": metric}
    for arm in ("B0", "M1", "M2_800_50", "LGB"):
        rng = np.random.default_rng(99_000_000 + rep); tracemalloc.start(); t0 = time.time()
        if arm == "B0": p = SD.d03.b0(Zt, yt, Zq)
        elif arm == "LGB": p = SD.d03.lgb_fit("regression", Xt, yt, Xq, rep)
        elif arm == "M1":
            import signal
            signal.signal(signal.SIGALRM, _alarm); signal.alarm(M1_CAP)
            try: p, ls = SD.d03.m1(Zt, yt, Zq, rng)
            except _Timeout:
                tracemalloc.stop(); out[arm] = dict(loss=None, time_s=float(M1_CAP), peak_mb=None, finite=False, timeout=True); continue
            finally: signal.alarm(0)
        else: p, ls, lam = SD.m2(Zt, yt, Zq, rng, 800, 50)
        dt = time.time() - t0; pk = tracemalloc.get_traced_memory()[1] / 2 ** 20; tracemalloc.stop()
        fin = bool(np.all(np.isfinite(p))); e = p - yq
        loss = (float(np.sqrt(np.mean(e ** 2))) if metric == "rmse" else float(np.mean(np.abs(e)))) if fin else None
        out[arm] = dict(loss=loss, time_s=dt, peak_mb=pk, finite=fin)
    return out


def units(phase):
    if phase == "smoke": return [("house_prices_ames", 0, 500)]
    return sorted([(t, r, n) for t in TASKS for n in sizes(t) for r in range(5)], key=lambda u: (-u[2], u))


def main():
    from research_v3.lib.common import run_pool, provenance
    ap = argparse.ArgumentParser(); ap.add_argument("phase", choices=["smoke", "s1"])
    ap.add_argument("--workers", type=int, default=4); ap.add_argument("--out", default=str(HERE / "raw_d4"))
    ap.add_argument("--shard", default="0/1"); a = ap.parse_args()
    i, k = map(int, a.shard.split("/")); U = units(a.phase)[i::k]
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / f"prov_d4_{a.phase}_{i}.json").write_text(json.dumps(provenance()))
    sys.exit(2 if run_pool(run, U, out / f"d4_{a.phase}_{i}.jsonl", a.workers) else 0)


if __name__ == "__main__":
    main()

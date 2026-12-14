"""D04-C — fresh confirmation of the multi-index learner (protocol.md). Frozen method = D04-D M1-ms (5 restarts,
common inner split, rank from {1,2,4}); baselines and estimators = locked D04-S / D04-D code.
  python research_v1/jobs/D04-C/sim_d04c.py {smoke,synth,real} [--workers N] [--out DIR]"""
import argparse, json, sys, time, traceback, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np

warnings.filterwarnings("ignore")
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2])); sys.path.insert(0, str(HERE.parent / "D04-S")); sys.path.insert(0, str(HERE.parent / "D04-D"))
import sim_d04 as D    # noqa: E402  (locked D04-S)
import sim_d04d as DD  # noqa: E402  (locked D04-D)

SIG = 0.3
GH = {"H01": (150, 2), "H02": (100, 3), "H03": (200, 2), "H04": (120, 1)}
NS = [4096, 8192]
SEEDS = range(10)
ARMS = ["M1-ms", "M1-oracleB", "B1", "B2", "B3", "SIR", "SAVE", "MLP-OPG"]
REAL = ["avocado_sales", "beijing_pm25", "mip2016_runtime"]
RARMS = ["M1-ms", "B1", "B2", "B3"]


def make(gen, n, s):
    d, r = GH[gen]
    seed = 85_000_000 + 1000 * int(gen[1:]) + 10 * NS.index(n) + s
    rng = np.random.default_rng(seed)
    B = np.linalg.qr(rng.standard_normal((d, r)))[0]
    if gen == "H04":  # correlated inputs: Toeplitz(0.5) covariance
        Lc = np.linalg.cholesky(0.5 ** np.abs(np.subtract.outer(np.arange(d), np.arange(d))))

    def draw(m, rg):
        if gen == "H03":
            x = rg.uniform(-np.sqrt(3), np.sqrt(3), size=(m, d))   # non-Gaussian inputs
        elif gen == "H04":
            x = rg.standard_normal((m, d)) @ Lc.T
        else:
            x = rg.standard_normal((m, d))
        u = x @ B
        if gen == "H01": f = np.cos(2 * u[:, 0]) + .5 * np.tanh(2 * u[:, 1])
        elif gen == "H02": f = u[:, 0] * u[:, 1] + np.sin(u[:, 2])
        elif gen == "H03": f = np.sin(2 * u[:, 0]) * np.exp(-.25 * u[:, 1] ** 2)
        else: f = np.log1p(np.exp(3 * u[:, 0])) / 3
        return x, f + SIG * rg.standard_normal(m)
    x, y = draw(n, np.random.default_rng(seed + 1)); xt, yt = draw(10_000, np.random.default_rng(seed + 2))
    return x, y, xt, yt, B, r


def m1ms(x, y, clf, s):
    split0 = D._split
    D._split = lambda m, seed, frac=.15: split0(m, s, frac)  # identical to D04-D M1-ms
    try:
        best = None
        for k in range(5):
            res = D.fit_m1(x, y, clf, s + 100_000 * k)
            if best is None or res[1] < best[1]: best = res
    finally:
        D._split = split0
    return best


def run_synth(gen, n, s, arm):
    x, y, xt, yt, B, r = make(gen, n, s)
    out = {"gen": gen, "n": n, "d": x.shape[1], "seed": s, "arm": arm, "r_true": r}
    t0 = time.time(); Bh = None
    if arm == "M1-ms":
        pred, _, Bh, rk = m1ms(x, y, False, s); out["rank"] = rk
    elif arm == "M1-oracleB": pred = DD.head_on(x, y, B, s); Bh = B
    elif arm == "B1": pred = D.fit_lgb(x, y, False, s)
    elif arm == "B2": pred = D.torch_fit(x, y, False, s, "mlp")[0]
    elif arm == "B3":
        pred, M, _ = D.fit_rfm(x, y, False, s)
        _, V = np.linalg.eigh(M if M.ndim == 2 else np.diag(M)); Bh = V[:, ::-1][:, :r]
    elif arm in ("SIR", "SAVE"): Bh = DD.sir_save(x, y, r, arm); pred = DD.head_on(x, y, Bh, s)
    elif arm == "MLP-OPG": Bh, _ = DD.mlp_opg(x, y, r, s); pred = DD.head_on(x, y, Bh, s)
    out["fit_s"] = time.time() - t0
    out["risk"] = float(((pred(xt) - yt) ** 2).mean())
    out["capture"], out["chance"] = D.capture(Bh, B)
    return out


def run_real(slug, rep, arm):
    """Descriptive fresh real check (registered splits of the confirmation partition), D04-S preprocessing."""
    from research_v1.lib import metrics, models, tasks
    X, y, meta = tasks.load(slug)
    _, tr, te = [s for s in tasks.splits(meta, y) if s[0] == rep][0]
    prep = models.NumericPrep().fit(X.iloc[tr]); xtr, xte = prep.transform(X.iloc[tr]), prep.transform(X.iloc[te])
    ytr = y[tr].astype(float); mu, sd = ytr.mean(), ytr.std() or 1.0; yy = (ytr - mu) / sd
    out = {"slug": slug, "rep": rep, "arm": arm, "d": int(xtr.shape[1]), "n_train": int(len(tr))}
    t0 = time.time()
    if arm == "B1": pred = D.fit_lgb(xtr, yy, False, rep)
    elif arm == "B2": pred = D.torch_fit(xtr, yy, False, rep, "mlp")[0]
    elif arm == "B3": pred = D.fit_rfm(xtr, yy, False, rep)[0]
    else:
        pred, _, _, rk = m1ms(xtr, yy, False, rep); out["rank"] = rk
    out["fit_s"] = time.time() - t0
    out["metrics"] = metrics.regression(y[te], pred(xte) * sd + mu)
    return out


def unit(u):
    t0 = time.time()
    try:
        r = run_real(*u[1:]) if u[0] == "real" else run_synth(*u[1:]); r["status"] = "ROW"
    except Exception as e:
        r = {"status": "IMPLEMENTATION_FAILURE", "error": repr(e), "traceback": traceback.format_exc()[-2000:]}
    r["unit"] = list(u); r["wall_s"] = time.time() - t0
    return r


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("phase", choices=["smoke", "synth", "real"])
    ap.add_argument("--workers", type=int, default=4); ap.add_argument("--out", default=str(HERE / "raw")); a = ap.parse_args()
    if a.phase == "smoke":
        U = [("syn", "H04", 4096, 0, arm) for arm in ARMS]
    elif a.phase == "synth":
        U = [("syn", g, n, s, arm) for g in GH for n in NS for s in SEEDS for arm in ARMS]
        cost = {"M1-ms": 5, "B3": 3}
        U.sort(key=lambda u: -u[2] * GH[u[1]][0] * cost.get(u[4], 1))
    else:
        U = [("real", t, r, arm) for t in REAL for r in range(3) for arm in RARMS]
    out = Path(a.out) / f"{a.phase}.jsonl"; out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        done = {json.dumps(r["unit"]) for r in map(json.loads, out.read_text().splitlines()) if r.get("status") == "ROW"}
    U = [u for u in U if json.dumps(list(u)) not in done]
    print(f"D04-C {a.phase}: {len(U)} units", flush=True)
    with Pool(a.workers, maxtasksperchild=2) as pool, open(out, "a") as f:
        for r in pool.imap_unordered(unit, U):
            f.write(json.dumps(r) + "\n"); f.flush()
            print(r["unit"], r["status"], r.get("risk"), r.get("capture"), r.get("error", "")[:200], f"{r['wall_s']:.0f}s", flush=True)


if __name__ == "__main__":
    main()

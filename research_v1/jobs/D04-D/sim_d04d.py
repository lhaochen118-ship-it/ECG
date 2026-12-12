"""D04-D: identifiability / sample efficiency of the multi-index learner (protocol.md).
Reuses the locked D04-S learners. Usage: python sim_d04d.py {smoke,full} [--workers N] [--out DIR]"""
import argparse, json, sys, time, traceback, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np

warnings.filterwarnings("ignore")
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "D04-S"))
import sim_d04 as D  # noqa: E402  (locked D04-S code)

SIG = 0.3
GD = {"G01": (100, 2), "G05": (200, 3), "G06": (100, 2), "G07": (500, 2)}
NS = [512, 1024, 2048, 4096, 8192]
ARMS = ["M1", "M1-ms", "M1-oracleB", "B1", "B2", "B3", "SIR", "SAVE", "MLP-OPG"]


def make(gen, n, s):
    d, r = GD[gen]
    seed = 75_000_000 + 1000 * int(gen[1:]) + 10 * NS.index(n) + s
    rng = np.random.default_rng(seed)
    if gen == "G05":
        B = D.true_B("G05", d, seed)
    else:
        B = np.linalg.qr(rng.standard_normal((d, r)))[0]

    def draw(m, rg):
        if gen == "G05":
            return D.gen_xy("G05", d, m, rg, B)
        x = rg.standard_normal((m, d)); u = x @ B
        f = u[:, 0] ** 2 + u[:, 1] ** 2 if gen == "G06" else np.sin(2 * u[:, 0]) + .5 * u[:, 1] ** 2
        return x, f + SIG * rg.standard_normal(m)
    x, y = draw(n, np.random.default_rng(seed + 1)); xt, yt = draw(10_000, np.random.default_rng(seed + 2))
    return x, y, xt, yt, B, r


def sir_save(x, y, r, kind, H=10):
    mu = x.mean(0); S = np.cov(x - mu, rowvar=False) + 1e-3 * np.eye(x.shape[1])
    w, V = np.linalg.eigh(S); Sih = V @ np.diag(w ** -.5) @ V.T
    z = (x - mu) @ Sih
    edges = np.quantile(y, np.linspace(0, 1, H + 1)); sl = np.clip(np.searchsorted(edges, y, side="right") - 1, 0, H - 1)
    M = np.zeros((x.shape[1],) * 2)
    for h in range(H):
        zh = z[sl == h]
        if len(zh) < 2: continue
        p = len(zh) / len(z)
        if kind == "SIR":
            m = zh.mean(0); M += p * np.outer(m, m)
        else:
            A = np.eye(x.shape[1]) - np.cov(zh, rowvar=False); M += p * A @ A
    _, U = np.linalg.eigh(M)
    return Sih @ U[:, ::-1][:, :r]


def mlp_opg(x, y, r, s):
    pred, _, _ = D.torch_fit(x, y, False, s, "mlp")
    # gradient of the fitted predictor (central differences along each coordinate, batched)
    eps = 1e-3; G = np.zeros_like(x)
    for j in range(x.shape[1]):
        e = np.zeros(x.shape[1]); e[j] = eps
        G[:, j] = (pred(x + e) - pred(x - e)) / (2 * eps)
    M = G.T @ G / len(G)
    _, U = np.linalg.eigh(M)
    return U[:, ::-1][:, :r], pred


def head_on(x, y, Bh, s):
    Q = np.linalg.qr(Bh)[0]
    return D.torch_fit(x, y, False, s, "smi", r=Q.shape[1], B_fixed=Q)[0]


def run(gen, n, s, arm):
    x, y, xt, yt, B, r = make(gen, n, s)
    out = {"gen": gen, "n": n, "d": x.shape[1], "seed": s, "arm": arm, "r_true": r}
    t0 = time.time(); Bh = None
    if arm == "M1":
        pred, _, Bh, rk = D.fit_m1(x, y, False, s); out["rank"] = rk
    elif arm == "M1-ms":
        split0 = D._split
        D._split = lambda m, seed, frac=.15: split0(m, s, frac)  # common inner-validation split across restarts
        try:
            best = None
            for k in range(5):
                res = D.fit_m1(x, y, False, s + 100_000 * k)
                if best is None or res[1] < best[1]: best = res
        finally:
            D._split = split0
        pred, _, Bh, rk = best; out["rank"] = rk
    elif arm == "M1-oracleB":
        pred = head_on(x, y, B, s); Bh = B
    elif arm == "B1": pred = D.fit_lgb(x, y, False, s)
    elif arm == "B2": pred = D.torch_fit(x, y, False, s, "mlp")[0]
    elif arm == "B3":
        pred, M, _ = D.fit_rfm(x, y, False, s)
        _, V = np.linalg.eigh(M if M.ndim == 2 else np.diag(M)); Bh = V[:, ::-1][:, :r]
    elif arm in ("SIR", "SAVE"):
        Bh = sir_save(x, y, r, arm); pred = head_on(x, y, Bh, s)
    elif arm == "MLP-OPG":
        Bh, _ = mlp_opg(x, y, r, s); pred = head_on(x, y, Bh, s)
    out["fit_s"] = time.time() - t0
    out["risk"] = float(((pred(xt) - yt) ** 2).mean())
    out["capture"], out["chance"] = D.capture(Bh, B)
    return out


def unit(u):
    t0 = time.time()
    try:
        r = run(*u); r["status"] = "ROW"
    except Exception as e:
        r = {"status": "IMPLEMENTATION_FAILURE", "error": repr(e), "traceback": traceback.format_exc()[-2000:]}
    r["unit"] = list(u); r["wall_s"] = time.time() - t0
    return r


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("phase", choices=["smoke", "full"])
    ap.add_argument("--workers", type=int, default=4); ap.add_argument("--out", default=str(HERE / "raw")); a = ap.parse_args()
    if a.phase == "smoke":
        U = [(g, 512, 0, arm) for g in ("G06",) for arm in ARMS]
    else:
        U = [(g, n, s, arm) for g in GD for n in NS for s in range(5) for arm in ARMS]
        cost = {"M1-ms": 5, "B3": 3, "M1": 1.5}
        U.sort(key=lambda u: -u[1] * GD[u[0]][0] * cost.get(u[3], 1))
    out = Path(a.out) / f"{a.phase}.jsonl"; out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        done = {json.dumps(r["unit"]) for r in map(json.loads, out.read_text().splitlines()) if r.get("status") == "ROW"}
    U = [u for u in U if json.dumps(list(u)) not in done]
    print(f"D04-D {a.phase}: {len(U)} units", flush=True)
    with Pool(a.workers, maxtasksperchild=2) as pool, open(out, "a") as f:
        for r in pool.imap_unordered(unit, U):
            f.write(json.dumps(r) + "\n"); f.flush()
            print(r["unit"], r["status"], r.get("risk"), r.get("capture"), r.get("error", "")[:200], f"{r['wall_s']:.0f}s", flush=True)


if __name__ == "__main__":
    main()

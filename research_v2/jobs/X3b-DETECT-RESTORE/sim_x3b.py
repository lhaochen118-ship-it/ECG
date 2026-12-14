"""X3b-DETECT-RESTORE: replay + drift detector; on an alarm the buffer is archived in a ledger (<= 4) and the next
model is chosen on the current-phase holdout among {fresh, keep, restore ledger entry} (protocol.md).
Usage: python sim_x3b.py {smoke,dev} [--workers 4]"""
import argparse, importlib.util, json, sys, time, traceback
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
_s = importlib.util.spec_from_file_location("d11", ROOT / "research_v1/jobs/D11-S/sim_d11.py")
d11 = importlib.util.module_from_spec(_s); _s.loader.exec_module(d11)
NP, NROW, D = d11.NP, d11.NROW, d11.D
STREAMS = ["T01", "T02", "T03", "T04", "T05"]
CHANGES = {"T01": {4, 7}, "T02": {4, 7}, "T03": {4, 7}, "T04": {4, 7, 8, 9}, "T05": set()}  # 1-based phases
ARMS = ["B1", "B2", "B3", "DF", "DR", "DF-always"]
LEDGER = 4
A = 0.05 / 9
SEEDS = [62_000_000 + s for s in range(5)]


def run(st, seed, arm):
    rng = np.random.default_rng(seed)
    X, Y = zip(*[d11.sample(st, ph, NROW, rng) for ph in range(1, NP + 1)])
    brng = np.random.default_rng(seed + 7); rs = seed % 100000
    hold = [np.random.default_rng(seed + 50 + t).random(NROW) < .2 for t in range(NP)]
    buf_x, buf_y, seen = np.empty((0, D)), np.empty(0, int), 0

    def reservoir(x, y):
        nonlocal buf_x, buf_y, seen
        for i in range(len(y)):
            seen += 1
            if len(buf_y) < 2000: buf_x = np.vstack([buf_x, x[i:i + 1]]); buf_y = np.append(buf_y, y[i])
            else:
                j = brng.integers(0, seen)
                if j < 2000: buf_x[j] = x[i]; buf_y[j] = y[i]

    def flush():
        nonlocal buf_x, buf_y, seen
        buf_x, buf_y, seen = np.empty((0, D)), np.empty(0, int), 0

    ledger = []  # archived (buf_x, buf_y, seen) snapshots, newest last
    tr0 = ~hold[0] if arm in ("DF", "DR") else np.ones(NROW, bool)
    active = d11.fit(X[0][tr0], Y[0][tr0], rs); hx, hy = X[0][hold[0]], Y[0][hold[0]]
    reservoir(X[0], Y[0]); loss, alarms, choices = [], [], []
    for t in range(1, NP):
        lt = d11.ll(active, X[t], Y[t]); loss.append(float(lt.mean()))
        if arm == "B1": active = d11.fit(np.vstack(X[:t + 1]), np.concatenate(Y[:t + 1]), rs + t)
        elif arm == "B2": active = d11.fit(np.vstack(X[t - 1:t + 1]), np.concatenate(Y[t - 1:t + 1]), rs + t)
        else:
            alarm = False
            if arm in ("DF", "DR"):
                lh = d11.ll(active, hx, hy); se = np.sqrt(lt.var(ddof=1) / len(lt) + lh.var(ddof=1) / len(lh))
                alarm = stats.norm.sf((lt.mean() - lh.mean()) / se) < A
                if alarm: alarms.append(t + 1)
                if alarm and arm == "DF": flush()
            elif arm == "DF-oracle" and (t + 1) in CHANGES[st]: flush()
            elif arm == "DF-always": flush()
            tr = ~hold[t] if arm in ("DF", "DR") else np.ones(NROW, bool)
            if arm == "DR" and alarm:  # choose fresh / keep / restore on the current-phase holdout (never on X[t+1])
                cur = (buf_x.copy(), buf_y.copy(), seen)
                cands = [("fresh", (np.empty((0, D)), np.empty(0, int), 0)), ("keep", cur)] + [(f"L{i}", e) for i, e in enumerate(ledger)]
                best = None
                for name, (bx, by, sn) in cands:
                    m = d11.fit(np.vstack([X[t][tr], bx]), np.concatenate([Y[t][tr], by]), rs + t)
                    h = float(d11.ll(m, X[t][hold[t]], Y[t][hold[t]]).mean())
                    if best is None or h < best[0]: best = (h, name, m, (bx, by, sn))
                ledger.append(cur); ledger[:] = ledger[-LEDGER:]
                buf_x, buf_y, seen = best[3][0].copy(), best[3][1].copy(), best[3][2]; active = best[2]; choices.append((t + 1, best[1]))  # copy: ledger entries stay frozen
            else:
                active = d11.fit(np.vstack([X[t][tr], buf_x]), np.concatenate([Y[t][tr], buf_y]), rs + t)
            hx, hy = X[t][hold[t]], Y[t][hold[t]]
        reservoir(X[t], Y[t])
    ch = CHANGES[st]; fa = [a for a in alarms if a not in ch]
    return dict(stream=st, seed=seed, arm=arm, cum_logloss=float(np.mean(loss)), phase_loss=loss, alarms=alarms,
                false_alarms=len(fa), detected=sorted(set(alarms) & ch), choices=choices)


def unit(u):
    t0 = time.time()
    try: r = run(*u); r["status"] = "ROW"
    except Exception as e: r = dict(status="IMPLEMENTATION_FAILURE", error=repr(e), traceback=traceback.format_exc()[-1500:])
    r["unit"] = list(u); r["wall_s"] = time.time() - t0; return r


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("phase", choices=["smoke", "dev"])
    ap.add_argument("--workers", type=int, default=4); a = ap.parse_args()
    U = [("T03", SEEDS[0], arm) for arm in ARMS] if a.phase == "smoke" else [(s, sd, arm) for s in STREAMS for sd in SEEDS for arm in ARMS]
    outp = HERE / "raw" / f"{a.phase}.jsonl"; outp.parent.mkdir(exist_ok=True)
    done = {tuple(json.loads(l)["unit"]) for l in open(outp)} if outp.exists() else set()
    with Pool(a.workers) as P, open(outp, "a") as f:
        for r in P.imap_unordered(unit, [u for u in U if u not in done]):
            f.write(json.dumps(r) + "\n"); f.flush(); print(r["unit"], r["status"], r.get("cum_logloss"), r.get("alarms"), f"{r['wall_s']:.0f}s", flush=True)


if __name__ == "__main__":
    main()

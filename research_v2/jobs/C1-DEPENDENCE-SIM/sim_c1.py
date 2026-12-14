"""C1-DEPENDENCE-SIM S1 (protocol.md). python sim_c1.py -> raw/s1.jsonl"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2]))
from research_v2.lib import eproc as E

S, V = .3, .5
DESIGNS = [("C0", None), ("C1", .2), ("C1", .5), ("C2", .5), ("C2", .8), ("C2", .95), ("C3", 5), ("C4", None)]


def u_proc(design, par, R, G, rng):
    if design == "C0": return rng.normal(0, np.sqrt(V), (R, G))
    if design == "C1":
        u = np.empty((R, G)); u[:, 0] = rng.normal(0, np.sqrt(V), R)
        for t in range(1, G): u[:, t] = par * u[:, t - 1] + np.sqrt(1 - par ** 2) * rng.normal(0, np.sqrt(V), R)
        return u
    if design == "C2":
        m = .5; s = np.empty((R, G)); s[:, 0] = rng.choice([-1., 1.], R)
        for t in range(1, G): s[:, t] = np.where(rng.random(R) < par, s[:, t - 1], -s[:, t - 1])
        return m * s + rng.normal(0, np.sqrt(V - m * m), (R, G))
    if design == "C3":
        nb = -(-G // par); return np.repeat(rng.normal(0, np.sqrt(V), (R, nb)), par, 1)[:, :G]
    a, b = (5, 10) if G == 50 else (10, 10)
    eta = rng.normal(0, np.sqrt(V), (R, a, b))
    u = (eta + np.roll(eta, 1, 1) + np.roll(eta, -1, 1) + np.roll(eta, 1, 2) + np.roll(eta, -1, 2)) / np.sqrt(5)
    u = u.reshape(R, G)
    return np.take_along_axis(u, np.argsort(rng.random((R, G)), 1), 1)


def block(Z, b=5):
    R, G = Z.shape; nb = G // b
    M = Z[:, :nb * b].reshape(R, nb, b).mean(2)
    return M[:, ::2]


S2_DESIGNS = [("C2", .95), ("C3", 5), ("C1", .8)]


def main(phase="s1"):
    f = open(HERE / f"raw/{phase}.jsonl", "w"); s2 = phase == "s2"
    for ci, (des, par) in enumerate(S2_DESIGNS if s2 else DESIGNS):
        if s2: ci = 100 + ci
        for G in ((100, 200) if s2 else (50, 100)):
            for delta in (0, .2):
                R = (2000 if delta == 0 else 500) if s2 else (300 if delta == 0 else 200)
                rng = np.random.default_rng(3_000_000 * (ci + 1) + G + int(delta * 10))
                Z = np.clip(S * (delta + u_proc(des, par, R, G, rng) + rng.normal(0, np.sqrt(V), (R, G))), -1, 1)
                for meth, X in (("D10", Z), ("block", block(Z))):
                    rj, st = E.grid(X)
                    row = dict(design=des, par=par, G=G, delta=delta, method=meth, R=R, rej=int(rj.sum()),
                               median_stop=float(np.median(st)), units=X.shape[1])
                    f.write(json.dumps(row) + "\n")
                print(des, par, G, delta, flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "s1")

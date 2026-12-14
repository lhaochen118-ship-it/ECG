"""C2 S1 numerical checks (THEORY.md). python check_c2.py -> raw/s1.jsonl"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2]))
from research_v2.lib import eproc as E

T, A = 200, .05


def chain(p, R, rng, up=.5):
    """Two-state chain on {-1,+1}: stay w.p. p; start from the stationary law P(+1) = up (up = .5: symmetric).
    For drift: transition to +1 w.p. q1 from +1 and q0 from -1 chosen to give stationary P(+1) = up."""
    Z = np.empty((R, T)); Z[:, 0] = np.where(rng.random(R) < up, 1., -1.)
    if up == .5: q1, q0 = p, 1 - p
    else: q1 = p; q0 = up * (1 - q1) / (1 - up)          # stationary: up = q0/(1 - q1 + q0)
    for t in range(1, T):
        pr = np.where(Z[:, t - 1] > 0, q1, q0); Z[:, t] = np.where(rng.random(R) < pr, 1., -1.)
    return Z


def route2(Z, rho):
    eps = np.concatenate([np.zeros((Z.shape[0], 1)), rho * np.maximum(Z[:, :-1], 0)], 1)
    lw = np.cumsum(np.log1p(E.GRID[None, None] * Z[..., None]) - np.log1p(E.GRID[None, None] * eps[..., None]), 1)
    m = lw.max(2, keepdims=True); lmix = (m + np.log(np.mean(np.exp(lw - m), 2, keepdims=True)))[..., 0]
    return lmix.max(1) >= np.log(1 / A), np.exp(lmix[:, -1]).mean()


def route1(Z, beta_gap, b=5, a1=.025, a2=.025):
    g = 1
    while True:
        J = (T + g) // (b + g)
        if (J - 1) * beta_gap(g) <= a2 or g > 100: break
        g += 1
    J = (T + g) // (b + g); starts = [j * (b + g) for j in range(J)]
    Y = np.stack([Z[:, s:s + b].mean(1) for s in starts], 1)
    return E.grid(Y, a1)[0], g, J


def main():
    f = open(HERE / "raw/s1.jsonl", "w"); rng = np.random.default_rng(6_000_000)
    z1 = np.where(rng.random(1000) < .5, 1., -1.); Z0 = np.repeat(z1[:, None], T, 1)
    r = E.grid(Z0)[0]
    f.write(json.dumps(dict(check="counterexample0", R=1000, d10_rej=int(r.sum()))) + "\n")
    for p in (.8, .95):
        rho = 2 * p - 1; beta = lambda g, rho=rho: abs(rho) ** g / 2
        for kind, up, R in (("null", .5, 300), ("drift", .55, 200)):
            Z = chain(p, R, np.random.default_rng(6_000_000 + int(p * 100) + (7 if kind == "drift" else 0)), up)
            d10 = E.grid(Z)[0]; r2, em = route2(Z, rho); r1, g, J = route1(Z, beta)
            row = dict(check="sign_chain", p=p, kind=kind, R=R, mean_Z=float(Z.mean()), d10_rej=int(d10.sum()),
                       route2_rej=int(r2.sum()), route2_mean_M_T=float(em), route1_rej=int(r1.sum()), route1_gap=g, route1_blocks=J)
            f.write(json.dumps(row) + "\n"); print(row, flush=True)


if __name__ == "__main__":
    main()

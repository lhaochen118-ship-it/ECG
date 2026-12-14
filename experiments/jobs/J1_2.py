"""J1.2 — FWER of the joint consolidation gate (Theorem 6, end to end). Gate G1a.

SYN-NULL (d=15) and SYN-REDUND (d=2, sigma=0.3), n in {500, 2000}; 200 / 100 seeds; alpha=0.05.
Each certified checkpoint is a simultaneous claim (baseline mode, Bonferroni over checkpoints), so a run is a
false consolidation if ANY certified checkpoint fails to lower the population joint risk by gamma relative to the
memory-only reference. Population risk = mean certification loss on N_pop = 20 000 fresh draws.
"""
import numpy as np

from bench import synth
from bench.stats import rate_ok
from experiments.jobs.common import certified_checkpoints, checkpoint_preds, fit_egc, memory_only_pred

N_POP = 20_000
CONFIG = {"null": dict(seeds=200), "redund": dict(seeds=100)}


def units(cfg):
    out = []
    for sc, c in CONFIG.items():
        for n in (500, 2000):
            for s in range(c["seeds"]):
                out.append(dict(uid=f"{sc}-n{n}-s{s}", scenario=sc, n=n, seed=s,
                                est_s=(6.0 if n == 2000 else 1.2) * (0.6 if sc == "redund" else 1.0)))
    return out


def _draw(sc, n, rng):
    return synth.syn_null(n, rng) if sc == "null" else synth.syn_redund(n, rng)


def run(u):
    rng = np.random.default_rng(12_000_000 + 10_000 * (u["scenario"] == "redund") + 1000 * (u["n"] == 2000) + u["seed"])
    X, y = _draw(u["scenario"], u["n"], rng)
    Xp, yp = _draw(u["scenario"], N_POP, rng)
    m = fit_egc(X, y, u["seed"])
    gamma = m.gamma
    ref = memory_only_pred(m, Xp)
    R_ref = float(np.mean(m.loss_.loss(yp, ref)))
    cert = certified_checkpoints(m)
    worst = None
    false_any = False
    if cert:
        preds = checkpoint_preds(m, Xp, cert)
        for c in cert:
            dR = float(np.mean(m.loss_.loss(yp, preds[c]))) - R_ref
            worst = dR if worst is None else max(worst, dR)
            false_any |= dR > -gamma
    sel = len(m.steps_)
    return [dict(scenario=u["scenario"], n=u["n"], seed=u["seed"], n_certified_steps=sel,
                 certified_checkpoints=cert, n_path=len(m.path_), R_ref=R_ref, worst_dR=worst,
                 false_consolidation=bool(false_any), fit_s=round(m.wall_fit_, 3))]


def reduce(rows, cfg):
    cells = {}
    for r in rows:
        cells.setdefault(f"{r['scenario']}-n{r['n']}", []).append(r)
    checks = {k: {**rate_ok(sum(r["false_consolidation"] for r in v), len(v), 0.05),
                  "mean_certified_steps": float(np.mean([r["n_certified_steps"] for r in v]))}
              for k, v in sorted(cells.items())}
    complete = all(len(cells.get(f"{sc}-n{n}", [])) == c["seeds"] for sc, c in CONFIG.items() for n in (500, 2000))
    ok = complete and all(c["ok"] for c in checks.values())
    return dict(gate="G1a", result="PASS" if ok else "FAIL", complete=complete, cells=checks,
                rule="false_consolidation_rate <= alpha + 3 SE in every configuration (null, redund)")

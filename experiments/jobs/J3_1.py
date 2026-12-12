"""J3.1 — adversarial validity test of the joint consolidation gate (Theorem 6 under hard nulls). Into G3.

Registry: SYN-NULL variants heavy_tail / duplicates / grouped, 200 seeds each; metric false_consolidation_rate.
Success: "≤ α + 3·SE cho các biến thể i.i.d.; vi phạm ở 'grouped' được tài liệu hóa."
Failure: "Vượt ngưỡng ở biến thể i.i.d."
Variants (bench.synth, d=15, X ~ U[0,1]^d, y independent of X in the population):
  * heavy_tail : y ~ Student-t(df=2) (infinite variance, outliers)               -> i.i.d., must hold
  * duplicates : ceil(n/2) null rows each appearing twice (S/V row leakage)      -> treated as i.i.d. variant
  * grouped    : 20-row groups sharing location + random effect (ICC 0.5)        -> non-i.i.d., out of scope, documented
n = 2000 (the registry gives no n; SYN-REDUND's n and J1.2's larger cell). alpha = 0.05 (default).
False consolidation = any certified checkpoint whose population joint risk (mean certification loss on N_pop=20 000
fresh draws from the variant's population: plain i.i.d. rows for duplicates, fresh groups for grouped) is not lower
than the memory-only reference by gamma — exactly J1.2's definition.
"""
import numpy as np

from bench import synth
from bench.stats import rate_ok
from experiments.jobs.common import certified_checkpoints, checkpoint_preds, fit_egc, memory_only_pred

N_POP = 20_000
N = 2000
SEEDS = 200
VARIANTS = ("heavy_tail", "duplicates", "grouped")
IID = {"heavy_tail": True, "duplicates": True, "grouped": False}


def units(cfg):
    est = {"heavy_tail": 6.0, "duplicates": 9.0, "grouped": 6.0}  # duplicates run the full 32-step path
    return [dict(uid=f"{v}-n{N}-s{s}", variant=v, n=N, seed=s, est_s=est[v]) for v in VARIANTS for s in range(SEEDS)]


def _draw(v, n, rng):
    if v == "heavy_tail":
        return synth.syn_null_heavy(n, rng)
    if v == "duplicates":
        return synth.syn_null_dup(n, rng)
    return synth.syn_null_grouped(n, rng)


def _draw_pop(v, n, rng):
    if v == "duplicates":
        return synth.syn_null(n, rng)  # the population of the duplicated sample: fresh unique null rows
    return _draw(v, n, rng)


def run(u):
    rng = np.random.default_rng(31_000_000 + 100_000 * VARIANTS.index(u["variant"]) + u["seed"])
    X, y = _draw(u["variant"], u["n"], rng)
    Xp, yp = _draw_pop(u["variant"], N_POP, rng)
    m = fit_egc(X, y, u["seed"])
    gamma = m.gamma
    ref = memory_only_pred(m, Xp)
    R_ref = float(np.mean(m.loss_.loss(yp, ref)))
    cert = certified_checkpoints(m)
    worst, false_any = None, False
    if cert:
        preds = checkpoint_preds(m, Xp, cert)
        for c in cert:
            dR = float(np.mean(m.loss_.loss(yp, preds[c]))) - R_ref
            worst = dR if worst is None else max(worst, dR)
            false_any |= dR > -gamma
    return [dict(variant=u["variant"], iid=IID[u["variant"]], n=u["n"], seed=u["seed"],
                 n_certified_steps=len(m.steps_), certified_checkpoints=cert, n_path=len(m.path_), R_ref=R_ref,
                 worst_dR=worst, false_consolidation=bool(false_any), fit_s=round(m.wall_fit_, 3))]


def reduce(rows, cfg):
    rows = [r for r in rows if r.get("job", "J3.1") == "J3.1"]
    cells = {v: [r for r in rows if r["variant"] == v] for v in VARIANTS}
    checks = {v: {**rate_ok(sum(r["false_consolidation"] for r in rs), len(rs), 0.05), "iid": IID[v],
                  "mean_certified_steps": float(np.mean([r["n_certified_steps"] for r in rs])),
                  "any_certified_rate": float(np.mean([r["n_certified_steps"] > 0 for r in rs]))}
              for v, rs in cells.items() if rs}
    complete = all(len(cells[v]) == SEEDS for v in VARIANTS)
    ok = complete and all(checks[v]["ok"] for v in VARIANTS if IID[v])
    grouped = checks.get("grouped")
    return dict(gate="G3", result="PASS" if ok else "FAIL", complete=complete, cells=checks,
                grouped_note=(None if grouped is None else
                              f"grouped (non-i.i.d., out of scope): rate={grouped['rate']:.3f} vs threshold "
                              f"{grouped['threshold']:.3f} -> {'within' if grouped['ok'] else 'VIOLATION (documented)'}"),
                rule="false_consolidation_rate <= alpha + 3 SE for the i.i.d. variants (heavy_tail, duplicates); "
                     "grouped is reported/documented, not part of the pass rule")

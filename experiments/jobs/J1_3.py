"""J1.3 — predictability sweep (Go-CLS core prediction). Gate G1b. Also emits the J1.7 lesion rows (same models).

SYN-MIX d=15, n=1000, sigma in {0.5, 1, 4}, 5 seeds. Baselines: memory-only, EGC-path (ungated).
EGC default prediction = refit on S u V (defaults_egc.refit); the certified S-model is reported too.
lesion_damage = RMSE(G only) - RMSE(joint), in support, refit model.
J1.7 rows: lesion after k in {0, T/2, T} certified steps (G_k = f0 + first k refitted steps).
"""
import numpy as np

from bench import synth
from experiments.jobs.common import fit_egc, memory_baseline, rmse

SIGMAS, SEEDS = (0.5, 1.0, 4.0), 5


def units(cfg):
    return [dict(uid=f"s{sig}-seed{s}", sigma=sig, seed=s, est_s=4.0) for sig in SIGMAS for s in range(SEEDS)]


def _g_prefix(m, X, k):
    G = np.full(len(X), m._rf_f0)
    for blk, H, eta in m._rf_steps[:k]:
        G = G + eta * np.clip(blk.predict(X), -H, H)
    return G


def run(u):
    rng = np.random.default_rng(13_000 + 100 * SIGMAS.index(u["sigma"]) + u["seed"])
    D = synth.syn_mix(1000, u["sigma"], rng, shift=0.5)
    X, y, Xt, ft, Xe, fe = D["X"], D["y"], D["Xt"], D["ft"], D["Xe"], D["fe"]
    m = fit_egc(X, y, u["seed"])
    m.refit(X, y)
    mem = memory_baseline(X, y, u["seed"])
    full_t = m.predict(Xt, refit=True)
    row = dict(sigma=u["sigma"], seed=u["seed"], n_certified_steps=len(m.steps_), n_path=len(m.path_),
               blocks=[s["spec"].name() for s in m.steps_],
               rmse_in_support=rmse(full_t, ft), rmse_extrapolation=rmse(m.predict(Xe, refit=True), fe),
               rmse_in_S=rmse(m.predict(Xt), ft), rmse_ex_S=rmse(m.predict(Xe), fe),
               rmse_in_path=rmse(m.predict(Xt, path=True), ft), rmse_ex_path=rmse(m.predict(Xe, path=True), fe),
               rmse_in_memory=rmse(mem(Xt), ft), rmse_ex_memory=rmse(mem(Xe), fe),
               lesion_damage=rmse(m.predict(Xt, refit=True, memory=False), ft) - rmse(full_t, ft),
               fit_s=round(m.wall_fit_, 3))
    T = len(m.steps_)
    j17 = []
    for name, k in (("0", 0), ("T/2", T // 2), ("T", T)):
        j17.append(dict(job="J1.7", sigma=u["sigma"], seed=u["seed"], k=name, k_steps=k, T=T,
                        lesion_damage=rmse(_g_prefix(m, Xt, k), ft) - rmse(full_t, ft)))
    return [row] + j17


def reduce(rows, cfg):
    rows = [r for r in rows if r.get("job", "J1.3") == "J1.3"]
    by = {s: [r for r in rows if r["sigma"] == s] for s in SIGMAS}
    mean = lambda v, k: float(np.mean([r[k] for r in v])) if v else float("nan")
    cert = [mean(by[s], "n_certified_steps") for s in SIGMAS]
    mono = all(cert[i] >= cert[i + 1] for i in range(len(cert) - 1))
    gate_vs_path = mean(by[4.0], "rmse_in_support") <= mean(by[4.0], "rmse_in_path")
    complete = all(len(by[s]) == SEEDS for s in SIGMAS)
    table = {str(s): {k: mean(by[s], k) for k in ("n_certified_steps", "rmse_in_support", "rmse_extrapolation",
                                                  "rmse_in_path", "rmse_in_memory", "lesion_damage")} for s in SIGMAS}
    ok = complete and mono and gate_vs_path
    return dict(gate="G1b", result="PASS" if ok else "FAIL", complete=complete, monotone=mono,
                egc_le_path_at_sigma4=bool(gate_vs_path), table=table,
                rule="certified steps decrease monotonically in sigma and EGC <= EGC-path RMSE at sigma=4")

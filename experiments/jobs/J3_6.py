"""J3.6 — quantitative check of the Go-CLS predictions (Sun et al. 2023) on the learning system. Into G3.

Registry: SYN-TS (linear teacher-student, N=100), snr in {0.25, 1, 4}, n in {200, 1000}, 10 seeds.
Baselines: full consolidation; no consolidation. Metrics: generalization_error, consolidated_fraction.
Success: "Hợp nhất có cổng xấp xỉ quy tắc tối ưu của Go-CLS (sai khác ≤ 10%)." Failure: "Không xấp xỉ."
Plan §16.5: Go-CLS "optimal consolidation level by SNR" <-> length of the certified segment; Go-CLS "knows the optimal
level and early-stops on the TRUE generalization error", EGC measures it on V.

Data: bench.synth.syn_ts_gocls — the Go-CLS convention (Var(w.x) = 1, SNR = per-sample signal/noise variance).
(bench.synth.syn_ts normalises |w|^2 = 1 with x ~ N(0, I/N), i.e. per-sample SNR = snr/100: every method would sit
at the "predict 0" error and the experiment would be degenerate.)
generalization_error = MSE against the noiseless teacher on 10 000 fresh points (1.0 = predicting 0).
Systems evaluated on the same test set:
  * gate      : EGC certified S-model (joint, clipped segment) = what the gate chose
  * prefix k  : joint system after the first k steps of EGC's own consolidation path (k = 0 = no consolidation,
                memory-only reference); "ckpt" = the geometric checkpoints the gate chooses from (clipped at M_c,
                exactly the certified candidates), "all" = every k in 0..T, unclipped
  * Go-CLS rule on EGC's path: oracle k* = argmin_k generalization error (early stopping on the true error)
  * path      : ungated EGC path (full consolidation of the OOF path); refit: EGC default prediction (S u V)
  * memory    : kernel memory on all n (no consolidation baseline)
  * Go-CLS student (analytic): linear student trained by gradient flow on all n examples from w=0;
    gocls_opt = oracle-early-stopped student (Go-CLS optimal), gocls_full = trained to convergence (OLS)
consolidated_fraction = certified steps / OOF path length T (0 if T = 0); oracle_fraction = k*_ckpt / T.
"""
import numpy as np

from bench import synth
from experiments.jobs.common import checkpoint_preds, chunked, fit_egc, memory_baseline, memory_only_pred

SNRS = (0.25, 1.0, 4.0)
NS = (200, 1000)
SEEDS = 10
N_DIM = 100
TOL = 0.10
_EST = {200: 6.0, 1000: 14.0}


def units(cfg):
    return [dict(uid=f"snr{snr}-n{n}-s{s}", snr=snr, n=n, seed=s, est_s=_EST[n])
            for snr in SNRS for n in NS for s in range(SEEDS)]


def _mse(p, f):
    return float(np.mean((np.asarray(p) - f) ** 2))


def prefix_errors(m, X, f, size=4096):
    """Generalization error of the joint system after k = 0..T path steps (unclipped cumulative change)."""
    T = len(m.path_)
    sse = np.zeros(T + 1)
    for lo in range(0, len(X), size):
        Z, fz = X[lo:lo + size], f[lo:lo + size]
        W = m.memory_.weights(Z)
        u = m.f0_ + W @ (m._yS - m.f0_)
        sse[0] += np.sum((u - fz) ** 2)
        for t in range(T):
            u = u + m._delta(m.path_[t], Z, W)
            sse[t + 1] += np.sum((u - fz) ** 2)
    return sse / len(X)


def gocls_student(X, y, w, Xt):
    """Linear student, gradient flow on (1/2n)|y - Xw|^2 from 0: w(t) = V diag(1 - e^{-lam t}) V' w_ols.
    Errors measured on the test inputs (same points as the other systems)."""
    lam, V = np.linalg.eigh(X.T @ X / len(y))
    lam = np.maximum(lam, 1e-12)
    a = V.T @ np.linalg.lstsq(X, y, rcond=None)[0]           # OLS / min-norm solution in the eigenbasis
    St = Xt.T @ Xt / len(Xt)
    ts = np.concatenate([[0.0], np.geomspace(1e-3 / lam.max(), 1e3 / lam.min(), 800)])
    errs = []
    for t in ts:
        dw = V @ ((1 - np.exp(-lam * t)) * a) - w
        errs.append(float(dw @ St @ dw))
    dw = V @ a - w
    full = float(dw @ St @ dw)
    i = int(np.argmin(errs))
    return dict(gocls_opt_err=min(errs[i], full), gocls_t_opt=float(ts[i]) if errs[i] <= full else None,
                gocls_full_err=full, gocls_none_err=errs[0])


def run(u):
    rng = np.random.default_rng(36_000_000 + 10_000 * SNRS.index(u["snr"]) + 1000 * NS.index(u["n"]) + u["seed"])
    D = synth.syn_ts_gocls(u["n"], u["snr"], rng, N=N_DIM)
    X, y, Xt, ft = D["X"], D["y"], D["Xt"], D["ft"]
    m = fit_egc(X, y, u["seed"])
    T, k = len(m.path_), len(m.steps_)
    p_gate = chunked(m.predict, Xt)
    ref0 = memory_only_pred(m, Xt)
    cps = sorted(c["segment"][1] for c in m.certificate_ if "segment" in c)
    ck = {0: _mse(ref0, ft)}
    if cps:
        ck.update({c: _mse(p, ft) for c, p in checkpoint_preds(m, Xt, cps).items()})
    k_ck = min(ck, key=lambda c: (ck[c], c))
    pe = prefix_errors(m, Xt, ft)
    k_all = int(np.argmin(pe))
    G = chunked(lambda A: m.predict(A, memory=False), Xt) - m.f0_
    m.refit(X, y)
    mem = memory_baseline(X, y, u["seed"])
    row = dict(snr=u["snr"], n=u["n"], N=N_DIM, seed=u["seed"], sigma=float(D["sigma"]),
               n_certified_steps=k, T=T, blocks=[s["spec"].name() for s in m.steps_],
               path_blocks=[s["spec"].name() for s in m.path_],
               consolidated_fraction=(k / T) if T else 0.0,
               consolidated_signal_fraction=float(G @ ft / (ft @ ft)),
               gen_err_gate=_mse(p_gate, ft), gen_err_no_consolidation=ck[0],
               gen_err_ckpt=[[int(c), float(e)] for c, e in sorted(ck.items())],
               k_oracle_ckpt=int(k_ck), gen_err_oracle_ckpt=float(ck[k_ck]),
               oracle_fraction=(k_ck / T) if T else 0.0,
               k_oracle_all=k_all, gen_err_oracle_all=float(pe[k_all]), gen_err_prefix=[float(e) for e in pe],
               gen_err_path=_mse(chunked(lambda A: m.predict(A, path=True), Xt), ft),
               gen_err_lesion=_mse(G + m.f0_, ft),
               gen_err_refit=_mse(chunked(lambda A: m.predict(A, refit=True), Xt), ft),
               gen_err_memory=_mse(mem(Xt), ft), fit_s=round(m.wall_fit_, 3))
    row.update(gocls_student(X, y, D["w"], Xt))
    row["rel_gap_rule"] = row["gen_err_gate"] / row["gen_err_oracle_ckpt"] - 1
    row["rel_gap_gocls_student"] = row["gen_err_refit"] / row["gocls_opt_err"] - 1
    return [row]


def reduce(rows, cfg):
    rows = [r for r in rows if r.get("job", "J3.6") == "J3.6"]
    complete = all(sum(1 for r in rows if r["snr"] == s and r["n"] == n) == SEEDS for s in SNRS for n in NS)
    keys = ("gen_err_gate", "gen_err_oracle_ckpt", "gen_err_oracle_all", "gen_err_no_consolidation", "gen_err_path",
            "gen_err_refit", "gen_err_memory", "gen_err_lesion", "gocls_opt_err", "gocls_full_err",
            "consolidated_fraction", "oracle_fraction", "consolidated_signal_fraction", "n_certified_steps", "T")
    cells, ok_cells = {}, []
    for s in SNRS:
        for n in NS:
            rs = [r for r in rows if r["snr"] == s and r["n"] == n]
            if not rs:
                continue
            c = {k: float(np.mean([r[k] for r in rs])) for k in keys}
            c["runs"] = len(rs)
            c["rel_gap_rule"] = c["gen_err_gate"] / c["gen_err_oracle_ckpt"] - 1
            c["rel_gap_rule_all"] = c["gen_err_gate"] / c["gen_err_oracle_all"] - 1
            c["rel_gap_gocls_student"] = c["gen_err_refit"] / c["gocls_opt_err"] - 1
            c["gate_beats_path"] = c["gen_err_gate"] < c["gen_err_path"]
            c["ok"] = c["rel_gap_rule"] <= TOL
            ok_cells.append(c["ok"])
            cells[f"snr{s}-n{n}"] = c
    ok = complete and all(ok_cells)
    low = [cells[f"snr0.25-n{n}"]["gate_beats_path"] for n in NS if f"snr0.25-n{n}" in cells]
    return dict(gate="G3", result="PASS" if ok else "FAIL", complete=complete, cells=cells,
                h22_gate_beats_full_path_at_snr_0_25=bool(low) and all(low),
                rule="in every (snr, n) cell: mean generalization error of the gated system <= 1.10 x mean error of "
                     "the Go-CLS optimal rule applied to the same consolidation path (oracle early stopping on the "
                     "true generalization error over the certifiable checkpoints, k=0 included); the gap to the "
                     "analytic Go-CLS student (oracle-stopped gradient flow) is reported as rel_gap_gocls_student")

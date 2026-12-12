"""J2.0 — TFM memory integration (H12). Gate G1d. GPU (RTX PRO 6000).

Datasets: 3 of the J1.5 sets (D-008: concrete, wine_quality, california_housing = small / medium / largest), one
80/20 split each, plus SYN-MIX n=10000 (sigma=1) for "pipeline runs for n <= 10000".
Memories: tabicl-v2 (always); tabpfn-2.5 only when its weights are present (licence acceptance by the owner).
Per unit: (1) EGC-TFM default fit + refit; (2) equivalence: the EGC-TFM predictor with 0 consolidation steps vs the
stock TFM on S (max |diff|), and the refit predictor with 0 steps vs the stock TFM on S∪V; (3) cost: EGC-TFM wall
(fit + refit + predict) / stock-TFM wall (fit + predict on the full train set).
Numerics: fp32 (use_amp=False) so the equivalence measures the method, not mixed-precision noise.
G1d: max |diff| <= 1e-4 everywhere and cost ratio <= 10 (plan §1389).
"""
import copy
import os
import time

import numpy as np

from bench import synth
from bench.datasets import load

SETS = ("concrete", "wine_quality", "california_housing")
TPFN25 = "tabpfn-v2.5-regressor-v2.5_default.ckpt"


def _mem_ok(mem):
    if mem == "tabicl-v2":
        return True
    from ecl.memory_tfm import _weights
    return _weights(TPFN25) is not None


def units(cfg):
    """cfg: memories, device ("cuda" | "cpu"), max_train (CPU variant: plan allows J2.0 on CPU with n <= 3000)."""
    mems = cfg.get("memories", ["tabicl-v2", "tabpfn-2.5"])
    device, max_train = cfg.get("device", "cuda"), cfg.get("max_train")
    sets = SETS + (("syn_mix_n10000",) if device == "cuda" else ())
    out = []
    for mem in mems:
        for i, ds in enumerate(sets):
            out.append(dict(uid=f"{mem}-{ds}-{device}", memory=mem, dataset=ds, di=i, device=device,
                            max_train=max_train, est_s=120.0 if "n10000" in ds else 60.0))
    return out


def _data(u):
    if u["dataset"] == "syn_mix_n10000":
        rng = np.random.default_rng(20_000_000)
        X = synth.draw_mix(12_500, rng)
        y = synth.f_mix(X) + rng.normal(size=len(X))
        return X[:10_000], y[:10_000], X[10_000:], y[10_000:]
    X, y, _, _ = load(u["dataset"])
    rng = np.random.default_rng(20_000_100 + u["di"])
    perm = rng.permutation(len(y))
    n_te = int(round(0.2 * len(y)))
    return X[perm[n_te:]], y[perm[n_te:]], X[perm[:n_te]], y[perm[:n_te]]


def run(u):
    from ecl.egc_tfm import EGCTFM
    from experiments.jobs.common import egc_kwargs, rmse
    if not _mem_ok(u["memory"]):
        return [dict(memory=u["memory"], dataset=u["dataset"], skipped="weights not available (licence)")]
    backend = "tabicl" if u["memory"].startswith("tabicl") else "tabpfn"
    device = u.get("device", "cuda")
    if device == "cpu":                       # one worker owns all vCPUs (runner pins BLAS to 1 thread)
        import torch
        torch.set_num_threads(os.cpu_count() or 1)
    mkw = dict(device=device, n_estimators=8)
    if backend == "tabicl":
        mkw.update(use_amp=False, batch_size=64)
    else:
        from ecl.memory_tfm import _weights
        mkw.update(model_path=_weights(TPFN25))
    Xtr, ytr, Xte, yte = _data(u)
    if u.get("max_train") and len(ytr) > u["max_train"]:          # fixed subsample (seeded), CPU variant only
        keep = np.sort(np.random.default_rng(20_000_200 + u["di"]).choice(len(ytr), u["max_train"], replace=False))
        Xtr, ytr = Xtr[keep], ytr[keep]
    seed = 1000 + u["di"]

    t0 = time.time()
    m = EGCTFM(memory=backend, memory_kwargs=mkw, random_state=seed, **egc_kwargs()).fit(Xtr, ytr)
    t_fit = time.time() - t0
    t0 = time.time()
    m.refit(Xtr, ytr)
    p_egc = m.predict(Xte, refit=True)
    t_refit_pred = time.time() - t0
    p_cert = m.predict(Xte)

    m0 = copy.copy(m)                                  # same fitted object, consolidation removed
    m0.steps_, m0.segments_, m0._rf_steps = [], [], []
    m0._rf_f0 = m._rf_f0
    m0._rf_res = ytr - m._rf_f0
    p0_S = m0.predict(Xte)
    p0_full = m0.predict(Xte, refit=True)

    t0 = time.time()
    stock_full = m.memory_.__class__(Xtr, backend=backend, seed=seed, **mkw).stock_predict(Xte, ytr)
    t_tfm = time.time() - t0
    stock_S = m.memory_.stock_predict(Xte, m._yS)

    return [dict(memory=u["memory"], dataset=u["dataset"], device=device, n_train=len(ytr), n_test=len(yte),
                 n_certified_steps=len(m.steps_), n_path=len(m.path_),
                 max_abs_diff_vs_tfm_S=float(np.max(np.abs(p0_S - stock_S))),
                 max_abs_diff_vs_tfm_full=float(np.max(np.abs(p0_full - stock_full))),
                 target_scale=float(np.std(ytr)),
                 rmse_egc_tfm=rmse(p_egc, yte), rmse_egc_tfm_certified=rmse(p_cert, yte), rmse_tfm=rmse(stock_full, yte),
                 fit_time=round(t_fit, 2), refit_predict_time=round(t_refit_pred, 2), tfm_time=round(t_tfm, 2),
                 cost_ratio=round((t_fit + t_refit_pred) / max(t_tfm, 1e-9), 2),
                 tfm_label_columns=m.memory_.calls, tfm_forwards=m.memory_.forwards, gpu=_gpu())]


def _gpu():
    try:
        import torch
        return torch.cuda.get_device_name(0) if torch.cuda.is_available() else "none"
    except Exception:
        return "none"


def reduce(rows, cfg):
    done = [r for r in rows if "skipped" not in r]
    skipped = sorted({r["memory"] for r in rows if "skipped" in r})
    diff_ok = all(r["max_abs_diff_vs_tfm_S"] <= 1e-4 and r["max_abs_diff_vs_tfm_full"] <= 1e-4 for r in done)
    cost_ok = all(r["cost_ratio"] <= 10 for r in done)
    n10k = any(r["dataset"] == "syn_mix_n10000" for r in done)   # needs the GPU variant
    ok = bool(done) and diff_ok and cost_ok and n10k
    return dict(gate="G1d", result="PASS" if ok else "FAIL", diff_ok=diff_ok, cost_ok=cost_ok, ran_n10000=n10k,
                memories_skipped=skipped,
                table=[{k: r[k] for k in ("memory", "dataset", "max_abs_diff_vs_tfm_S", "max_abs_diff_vs_tfm_full",
                                          "cost_ratio", "rmse_egc_tfm", "rmse_tfm", "n_certified_steps")} for r in done],
                rule="EGC-TFM reproduces TFM when G is constant (<= 1e-4) and costs <= 10 x TFM; n <= 10000 runs",
                on_fail="use the kernel memory in J2.1 and narrow the claim")

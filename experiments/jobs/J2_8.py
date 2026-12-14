"""J2.8 — compute-cost profile (H20). Non-blocking.

Registry: SYN-MIX (bench.synth.draw_mix / f_mix, d = D_MIX = 15 natively, sigma = 1), n in {1000, 5000, 20000};
2000 fresh test points per n. Metrics: wall time per stage and peak memory. Success (plan): n = 20000 runs in
< 30 min (kernel memory / TFM); failure: n = 20000 does not run.

Units = (method, n). cfg "device" selects the shard: "cpu" (default) -> CPU methods, "cuda" -> GPU methods.
  CPU  egc_kernel          default EGC (configs/egc_default.json), fit + refit + predict(refit=True)
       kernel_memory_only  KernelMemory on the whole train set (same gamma / lambda rule, novelty-gate default)
       hgb                 HistGradientBoostingRegressor defaults
  GPU  egc_tfm             EGCTFM(memory="tabicl", memory_kwargs=dict(device, n_estimators=8)), fit + refit + predict
       tfm_stock           stock TabICL (same kwargs) fitted on the train set, predict (TFMMemory.stock_predict)
Stages (seconds): egc_kernel  memory (S memory + W_SS, W_VS), fold_memory (per-fold memories of the proposal engine),
  path (excl. fold_memory), certify, refit, predict; egc_tfm  tfm (all TFM calls inside fit), path (excl. tfm),
  certify, refit, predict; kernel_memory_only  memory, predict; hgb  fit, predict; tfm_stock  fit_predict.
  total = sum of the stages; feasible = completed and total < 1800 s.
Isolation: every unit runs in a FRESH python subprocess (clean high-water RSS, no state shared with earlier units of
the pool worker). peak_rss_mb = ru_maxrss of that subprocess (whole process, incl. interpreter + data);
peak_rss_delta_mb = peak minus ru_maxrss just before the method starts; GPU: torch.cuda.max_memory_allocated.
BLAS threads = job_cfg "threads" if given, else the worker's OMP_NUM_THREADS (runner cfg "threads", default 1);
the value used is recorded per row. Run the shard with workers=1 so concurrent units do not distort the timings
(and n=20000 kernel memory needs ~16 GB RAM by itself).
Time cap: the subprocess is killed after cfg "cap_s" (default 3600 s = 2 x the criterion); stage rows printed before
the kill are kept and the unit is reported timed_out (not feasible). A killed subprocess (e.g. OOM) -> crashed.
GPU units on a machine without CUDA return a row skipped="no CUDA" (reduce -> INCOMPLETE for them).
No Nyström approximation is added (ecl/ changes would need equivalence tests): the exact kernel memory is measured.
"""
import json
import os
import subprocess
import sys
import time

import numpy as np

NS = (1000, 5000, 20000)
D = 15
SIGMA = 1.0
N_TEST = 2000
CRIT_S = 1800.0
CPU_METHODS = ("egc_kernel", "kernel_memory_only", "hgb")
GPU_METHODS = ("egc_tfm", "tfm_stock")
# single-thread local seconds (measured n<=10000, kernel memory ~ n^3 beyond); only used for LPT order / runner budget
_EST = dict(egc_kernel={1000: 5, 5000: 50, 20000: 2600}, kernel_memory_only={1000: 2, 5000: 30, 20000: 1800},
            hgb={1000: 1, 5000: 1, 20000: 2}, egc_tfm={1000: 90, 5000: 180, 20000: 900},
            tfm_stock={1000: 30, 5000: 60, 20000: 240})
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def units(cfg):
    device = cfg.get("device", "cpu")
    methods = GPU_METHODS if device == "cuda" else CPU_METHODS
    threads, cap = cfg.get("threads"), float(cfg.get("cap_s", 3600))
    return [dict(uid=f"{mth}-n{n}" + (f"-t{threads}" if threads else ""), method=mth, n=n, d=D,
                 device=device, threads=threads, cap_s=cap, est_s=float(_EST[mth][n]))
            for mth in methods for n in NS]


def _data(n):
    from bench import synth
    assert synth.D_MIX == D
    rng = np.random.default_rng(28_000_000 + n)
    X = synth.draw_mix(n + N_TEST, rng)
    y = synth.f_mix(X) + SIGMA * rng.normal(size=len(X))
    return X[:n], y[:n], X[n:], synth.f_mix(X[n:])


def _rss_mb():
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def _emit(**kw):
    print("J28ROW " + json.dumps(kw, default=float), flush=True)


def _child(u):
    """Runs in the fresh subprocess: prints one J28ROW line per finished stage, then a final one."""
    from experiments.jobs.common import defaults, egc_kwargs, rmse
    seed = 28_000 + u["n"]
    mth = u["method"]
    dev = u.get("tfm_device", "cuda")             # "cpu" only for local smoke tests of the TFM code path
    gpu = mth in GPU_METHODS and dev == "cuda"
    if gpu:
        import torch
        if not torch.cuda.is_available():
            _emit(final=True, skipped="no CUDA")
            return
        torch.cuda.reset_peak_memory_stats()
    Xtr, ytr, Xte, fte = _data(u["n"])
    base = _rss_mb()
    st = {}

    def stage(name, t0):
        st[name] = round(time.time() - t0, 3)
        _emit(stage=name, seconds=st[name], rss_mb=round(_rss_mb(), 1))

    extra = {}
    if mth == "egc_kernel":
        from ecl import EGC

        class Timed(EGC):
            fold_s = path_s = cert_s = 0.0

            def _init_folds(self, yS):
                t = time.time()
                super()._init_folds(yS)
                self.fold_s += time.time() - t

            def _build_path(self, *a):
                t = time.time()
                out = super()._build_path(*a)
                self.path_s += time.time() - t
                return out

            def _certify_path(self, *a):
                t = time.time()
                out = super()._certify_path(*a)
                self.cert_s += time.time() - t
                return out

        t0 = time.time()
        m = Timed(random_state=seed, **egc_kwargs()).fit(Xtr, ytr)
        fit_s = time.time() - t0
        st.update(memory=round(fit_s - m.path_s - m.cert_s, 3), fold_memory=round(m.fold_s, 3),
                  path=round(m.path_s - m.fold_s, 3), certify=round(m.cert_s, 3))
        _emit(stage="fit", seconds=round(fit_s, 3), rss_mb=round(_rss_mb(), 1))
        t0 = time.time()
        m.refit(Xtr, ytr)
        stage("refit", t0)
        t0 = time.time()
        p = m.predict(Xte, refit=True)
        stage("predict", t0)
        extra = dict(n_certified_steps=len(m.steps_), n_path=len(m.path_))
    elif mth == "kernel_memory_only":
        from experiments.jobs.common import memory_baseline
        t0 = time.time()
        f = memory_baseline(Xtr, ytr, seed, familiarity=defaults()["memory"]["novelty_gate"])
        stage("memory", t0)
        t0 = time.time()
        p = f(Xte)
        stage("predict", t0)
    elif mth == "hgb":
        from experiments.jobs.common import hgb
        t0 = time.time()
        h = hgb(Xtr, ytr, seed)
        stage("fit", t0)
        t0 = time.time()
        p = h.predict(Xte)
        stage("predict", t0)
    elif mth == "egc_tfm":
        from ecl.egc_tfm import EGCTFM

        class TimedT(EGCTFM):
            tfm_s = path_s = cert_s = 0.0

            def _F_at(self, *a):
                t = time.time()
                out = super()._F_at(*a)
                self.tfm_s += time.time() - t
                return out

            def _build_path(self, *a):
                t = time.time()
                out = super()._build_path(*a)
                self.path_s += time.time() - t
                return out

            def _certify_path(self, *a):
                t = time.time()
                out = super()._certify_path(*a)
                self.cert_s += time.time() - t
                return out

        mkw = dict(device=dev, n_estimators=8)
        t0 = time.time()
        m = TimedT(memory="tabicl", memory_kwargs=mkw, random_state=seed, **egc_kwargs()).fit(Xtr, ytr)
        fit_s = time.time() - t0
        st.update(tfm=round(m.tfm_s, 3), path=round(m.path_s - m.tfm_s, 3), certify=round(m.cert_s, 3),
                  other_fit=round(fit_s - m.path_s - m.cert_s, 3))
        _emit(stage="fit", seconds=round(fit_s, 3), rss_mb=round(_rss_mb(), 1))
        t0 = time.time()
        m.refit(Xtr, ytr)
        stage("refit", t0)
        t0 = time.time()
        p = m.predict(Xte, refit=True)
        stage("predict", t0)
        extra = dict(n_certified_steps=len(m.steps_), n_path=len(m.path_), tfm_label_columns=m.memory_.calls)
    elif mth == "tfm_stock":
        from ecl.memory_tfm import TFMMemory
        t0 = time.time()
        p = TFMMemory(Xtr, backend="tabicl", seed=seed, device=dev, n_estimators=8).stock_predict(Xte, ytr)
        stage("fit_predict", t0)
    else:
        raise ValueError(mth)
    if gpu:
        import torch
        extra.update(gpu_peak_mb=round(torch.cuda.max_memory_allocated() / 2**20, 1),
                     gpu=torch.cuda.get_device_name(0))
    _emit(final=True, stages=st, total_s=round(sum(st.values()), 3), peak_rss_mb=round(_rss_mb(), 1),
          peak_rss_delta_mb=round(_rss_mb() - base, 1), rmse_vs_f=rmse(p, fte), **extra)


def run(u):
    from experiments.jobs.common import defaults_hash
    env = dict(os.environ, PYTHONPATH=ROOT + os.pathsep + os.environ.get("PYTHONPATH", ""))
    threads = int(u.get("threads") or os.environ.get("OMP_NUM_THREADS") or 1)   # job_cfg, else the worker's
    for v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        env[v] = str(threads)
    cmd = [sys.executable, "-c", "import json, sys; from experiments.jobs.J2_8 import _child; "
                                 "_child(json.loads(sys.argv[1]))", json.dumps(u)]
    t0 = time.time()
    status, out, err = "ok", "", ""
    try:
        cp = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, timeout=u["cap_s"])
        out, err = cp.stdout, cp.stderr
        if cp.returncode != 0:
            status = f"crashed rc={cp.returncode}"
    except subprocess.TimeoutExpired as e:
        status = "timed_out"
        out = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
    wall = time.time() - t0
    recs = [json.loads(line[7:]) for line in out.splitlines() if line.startswith("J28ROW ")]
    final = next((r for r in recs if r.get("final")), None)
    row = dict(method=u["method"], n=u["n"], d=u["d"], device=u["device"], threads=threads, cap_s=u["cap_s"],
               status=status, subprocess_wall_s=round(wall, 3), defaults_hash=defaults_hash())
    if final is not None and "skipped" in final:
        row["skipped"] = final["skipped"]
        return [row]
    if final is None:     # timed out / crashed: keep the stages that finished
        st = {r["stage"]: r["seconds"] for r in recs if "stage" in r}
        row.update(completed=False, stages_done=st, partial_total_s=round(sum(st.values()), 3),
                   last_rss_mb=max([r["rss_mb"] for r in recs if "rss_mb" in r], default=None),
                   stderr_tail=err[-2000:] if status != "timed_out" else "")
        return [row]
    row.update({k: v for k, v in final.items() if k != "final"}, completed=True,
               feasible=bool(final["total_s"] < CRIT_S))
    return [row]


def reduce(rows, cfg):
    expected = [(m, n) for m in CPU_METHODS + GPU_METHODS for n in NS]
    by = {(r["method"], r["n"]): r for r in rows}
    table = {}
    for (mth, n), r in sorted(by.items()):
        if "skipped" in r:
            table[f"{mth}/n{n}"] = dict(skipped=r["skipped"])
            continue
        table[f"{mth}/n{n}"] = dict(completed=r.get("completed"), status=r["status"],
                                    total_s=r.get("total_s", r.get("partial_total_s")),
                                    stages=r.get("stages", r.get("stages_done")),
                                    peak_rss_mb=r.get("peak_rss_mb", r.get("last_rss_mb")),
                                    peak_rss_delta_mb=r.get("peak_rss_delta_mb"), gpu_peak_mb=r.get("gpu_peak_mb"),
                                    threads=r["threads"], feasible=r.get("feasible", False),
                                    rmse_vs_f=r.get("rmse_vs_f"), n_certified_steps=r.get("n_certified_steps"))

    def verdict(methods):
        big = [by.get((m, 20000)) for m in methods]
        if any(r is not None and "skipped" not in r and not r.get("feasible", False) for r in big):
            return "NOT_SUPPORTED"
        if any(r is None or "skipped" in r for r in big):
            return "INCOMPLETE"
        return "SUPPORT"

    missing = [f"{m}/n{n}" for m, n in expected if (m, n) not in by or "skipped" in by[(m, n)]]
    egc_ok = [m for m in ("egc_kernel", "egc_tfm") if by.get((m, 20000), {}).get("feasible")]
    return dict(hypothesis="H20", result=verdict(CPU_METHODS + GPU_METHODS), complete=not missing,
                result_cpu=verdict(CPU_METHODS), result_gpu=verdict(GPU_METHODS), missing=missing,
                egc_variants_feasible_n20000=egc_ok,
                defaults_hashes=sorted({r.get("defaults_hash") for r in rows}), table=table,
                rule="every method completes n=20000 (SYN-MIX, d=15) in < 30 min (fresh process, cap 2x); "
                     "GPU units missing/skipped -> INCOMPLETE; egc_variants_feasible_n20000 = the plan's "
                     "'kernel (Nystrom) or TFM' reading")

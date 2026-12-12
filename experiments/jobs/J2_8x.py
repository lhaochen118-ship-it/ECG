"""J2.8x — H20 continued (owner, 2026-12-12: "supported branches keep running"). EXPLORATORY scale-up of J2.8 beyond
the registry grid, same code path (experiments/jobs/J2_8.run: SYN-MIX d=15, fresh process per unit, stage timing,
peak memory, cap kill -> timed_out). Fixed before any row (D-015):
  n = 50000 for every method; n = 100000 for egc_tfm, tfm_stock, hgb (kernel memory is O(n^2) memory, O(n^3) time:
  ~80 GB / several hours at 100000, so it is not attempted there — that is the stated limit, not a result).
  All units on the RTX machine (48 vCPU, 185 GB): 1 worker, 16 BLAS threads, cap 3600 s per unit.
Reduce: per method and n: wall time, peak RSS / GPU memory, feasible = finished in < 1800 s (the H20 criterion);
log-log time exponent per method across J2.8 (n = 1000, 5000, 20000) and these n. No gate.
"""
import json
import os

import numpy as np

from experiments.jobs import J2_8 as B

NS_ALL = (50000,)
NS_BIG = (100000,)
BIG_METHODS = ("egc_tfm", "tfm_stock", "hgb")
ROOT = B.ROOT


def units(cfg):
    threads, cap = cfg.get("threads", 16), float(cfg.get("cap_s", 3600))
    out = []
    for mth in B.CPU_METHODS + B.GPU_METHODS:
        for n in NS_ALL + (NS_BIG if mth in BIG_METHODS else ()):
            dev = "cuda" if mth in B.GPU_METHODS else "cpu"
            est = dict(egc_kernel=3600, kernel_memory_only=3600, hgb=10, egc_tfm=600, tfm_stock=120)[mth]
            out.append(dict(uid=f"{mth}-n{n}-t{threads}", method=mth, n=n, d=B.D, device=dev, threads=threads,
                            cap_s=cap, est_s=float(est * (n / 50000) ** 2)))
    return out


def run(u):
    return B.run(u)


def _base_rows():
    rows = []
    d = os.path.join(ROOT, "results", "raw", "J2.8")
    for sub in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        f = os.path.join(d, sub, "rows.jsonl")
        if os.path.exists(f):
            rows += [json.loads(x) for x in open(f) if x.strip()]
    return rows


def reduce(rows, cfg):
    def key(r):
        return r.get("method"), r.get("n")
    allr = [r for r in _base_rows() + rows if r.get("completed")]
    table = {}
    for r in rows:
        t = r.get("total_s") or r.get("wall_s")
        table[f"{r.get('method')}-n{r.get('n')}"] = dict(status=r.get("status"), total_s=t,
                                                         peak_rss_mb=r.get("peak_rss_mb"),
                                                         gpu_peak_mb=r.get("gpu_peak_mb"),
                                                         feasible=r.get("completed") and t is not None
                                                         and t < B.CRIT_S)
    expo = {}
    for m in B.CPU_METHODS + B.GPU_METHODS:
        pts = sorted({key(r)[1]: (r.get("total_s") or r.get("wall_s")) for r in allr if r.get("method") == m}.items())
        pts = [(n, t) for n, t in pts if t and t > 0]
        if len(pts) >= 2:
            x, y = np.log([p[0] for p in pts]), np.log([p[1] for p in pts])
            expo[m] = dict(exponent=float(np.polyfit(x, y, 1)[0]), points=pts)
    exp_units = {u["uid"].rsplit("-t", 1)[0] for u in units(cfg)}
    have = {f"{r.get('method')}-n{r.get('n')}" for r in rows}
    return dict(hypothesis="H20 (exploratory scale-up)", result="INFO", complete=exp_units <= have,
                missing=sorted(exp_units - have), table=table, time_exponent=expo,
                rule="exploratory: feasible = status ok and total < 1800 s; no gate (D-015)")

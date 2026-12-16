"""VECTOR runner: python -m research_v7.vector.experiments.run <job> <module> <level> [--workers 4]
Process pool (BLAS threads = 1 per worker), LPT order by unit cost, one JSON line per finished unit (flushed), resume
by unit_id, full level refused unless the job lock verifies. Progress (percent only) goes to raw/<level>/progress.txt."""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from concurrent.futures.process import BrokenProcessPool
import importlib
import json
import subprocess
import sys
import time
from multiprocessing import get_context
from pathlib import Path

from research_v7.vector.experiments.common import dumps
from research_v7.vector.protocols.lock import ROOT, job_dir, verify


def _versions():
    import cvxpy
    import numpy
    import scipy
    return dict(numpy=numpy.__version__, scipy=scipy.__version__, cvxpy=cvxpy.__version__)


def shard_units(units, i, N):
    """Deterministic greedy LPT partition of the units into N shards (by cost, ties by unit_id)."""
    load = [0.0] * N
    mine = []
    for u in sorted(units, key=lambda u: (-u.get("cost", 1.0), u["unit_id"])):
        j = min(range(N), key=lambda s: (load[s], s))
        load[j] += u.get("cost", 1.0)
        if j == i:
            mine.append(u)
    return mine


def _work(args):
    module, u = args
    mod = importlib.import_module(f"research_v7.vector.experiments.{module}")
    t0 = time.time()
    try:
        out = mod.unit(u)
        err = None
    except Exception as e:                      # recorded, never silently dropped
        out, err = None, f"{type(e).__name__}: {e}"
    return u, out, err, time.time() - t0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("job")
    ap.add_argument("module")
    ap.add_argument("level")
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 4)
    ap.add_argument("--shard", default=None, help="i/N: run only shard i of N (greedy LPT balance by unit cost)")
    ap.add_argument("--out", default=None, help="output dir (default results/<job>/raw/<level>)")
    a = ap.parse_args(argv)
    if a.level == "full":
        ok, bad = verify(a.job)
        if not ok:
            sys.exit(f"lock check failed: {bad}")
    mod = importlib.import_module(f"research_v7.vector.experiments.{a.module}")
    units = mod.units(a.level)
    ids = [u["unit_id"] for u in units]
    if len(set(ids)) != len(ids):
        sys.exit("duplicate unit ids")
    if a.shard:
        i, N = (int(x) for x in a.shard.split("/"))
        units = shard_units(units, i, N)
    d = Path(a.out) if a.out else job_dir(a.job) / "raw" / a.level
    d.mkdir(parents=True, exist_ok=True)
    rows_p = d / "rows.jsonl"
    done = set()
    if rows_p.exists():
        for line in rows_p.read_text().splitlines():
            r = json.loads(line)
            if r.get("err") is None:
                done.add(r["unit"]["unit_id"])
    todo = sorted([u for u in units if u["unit_id"] not in done], key=lambda u: -u.get("cost", 1.0))
    head = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    meta = dict(job=a.job, module=a.module, level=a.level, n_units=len(units), todo=len(todo), head=head,
                workers=a.workers, python=sys.version.split()[0], shard=a.shard, versions=_versions(), start=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    with open(d / "run_meta.jsonl", "a") as fm:
        fm.write(json.dumps(meta) + "\n")
    tot_cost = sum(u.get("cost", 1.0) for u in todo) or 1.0
    acc, last = 0.0, -1
    t0 = time.time()
    workers, pending = a.workers, list(todo)
    with open(rows_p, "a") as f:
        while pending:
            # a worker killed by the OS (e.g. cgroup OOM) breaks the executor instead of hanging it (multiprocessing.Pool
            # hangs forever on a lost task): the unfinished units are re-run with half the workers (OPS: OOM -> fewer workers)
            finished = set()
            try:
                with ProcessPoolExecutor(workers, mp_context=get_context("spawn")) as ex:
                    futs = [ex.submit(_work, (a.module, u)) for u in pending]
                    for fu in as_completed(futs):
                        u, out, err, dt = fu.result()
                        f.write(dumps(dict(unit=u, out=out, err=err, rt=round(dt, 3))) + "\n")
                        f.flush()
                        finished.add(u["unit_id"])
                        acc += u.get("cost", 1.0)
                        pct = int(100 * acc / tot_cost)
                        if pct != last:
                            last = pct
                            (d / "progress.txt").write_text(f"{pct}% ({time.time() - t0:.0f}s)\n")
                pending = []
            except BrokenProcessPool:
                pending = [u for u in pending if u["unit_id"] not in finished]
                if workers == 1:
                    sys.exit(f"worker died with workers=1 on {len(pending)} units")
                workers = max(1, workers // 2)
                with open(d / "run_meta.jsonl", "a") as fm:
                    fm.write(json.dumps(dict(broken_pool=True, retry_workers=workers, left=len(pending))) + "\n")
    with open(d / "run_meta.jsonl", "a") as fm:
        fm.write(json.dumps(dict(end=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                 wall_s=round(time.time() - t0, 1))) + "\n")


if __name__ == "__main__":
    main()

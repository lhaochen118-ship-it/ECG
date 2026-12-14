"""Unit runner used inside every Kaggle session (and for local smoke tests).

A job module (experiments/jobs/J1_2.py, ...) exposes
    units(cfg)  -> list of dicts, each with a unique "uid" and an estimated cost "est_s"
    run(unit)   -> list of result rows (dicts); must be deterministic given the unit (own RNG seed)
    reduce(rows, cfg) -> dict  (optional; used by ops/merge.py, never inside a shard)

Inherited operating rules (knowledge/; IDs in brackets):
  * processes, not BLAS threads: OMP/MKL/OPENBLAS = 1 per worker, workers = vCPU   [HMM-OPS-61, HMMREF-R20]
  * dynamic queue in LPT order, never static i::n splits                           [HMM-OPS-49, HMM-OPS-44]
  * every unit's rows are written the moment it finishes; a re-push skips them     [HMM-OPS-52, HMM-OPS-54]
  * time budget: no new unit once elapsed + 1.5 x est would pass the budget (12 h cap) [HMM-OPS-10]
  * worker OOM-kill -> BrokenProcessPool -> rerun the rest with half the workers   [HMM-OPS-62]
  * workers get oom_score_adj=1000 so the kernel kills a worker, not the parent    [HMM-OPS-62]
  * heartbeat every 300 s with RSS so a hang is visible                            [HMM-OPS-63]
  * meta.json is written LAST: its presence means the shard finished               [HMM-OPS-12, HMM-OPS-84]
  * a unit exception is never swallowed: printed, counted, rc=2, "ECG_JOB_FAILED"  [HMM-OPS-68]
Results are bitwise independent of the number of workers (each unit owns its RNG).
"""
from __future__ import annotations

import os

import sys as _sys

_THREADS = "1"                                # cfg {"threads": k}: k BLAS threads per worker (big-RAM 48-core RTX
try:                                          # sessions run few workers x several threads; default 1 x vCPU)
    if len(_sys.argv) > 1 and _sys.argv[1].lstrip().startswith("{"):
        import json as _json
        _THREADS = str(int(_json.loads(_sys.argv[1]).get("threads") or 1))
except (ValueError, TypeError):
    pass
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, _THREADS)

import concurrent.futures as cf
import importlib
import json
import platform
import resource
import sys
import threading
import time
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


def job_module(job_id):
    return importlib.import_module("experiments.jobs." + job_id.replace(".", "_"))


def lpt_shards(units, n_shards):
    """Longest-processing-time-first bin packing: deterministic, balanced shards."""
    order = sorted(units, key=lambda u: (-u.get("est_s", 1.0), u["uid"]))
    loads, bins = [0.0] * n_shards, [[] for _ in range(n_shards)]
    for u in order:
        k = min(range(n_shards), key=lambda i: (loads[i], i))
        bins[k].append(u)
        loads[k] += u.get("est_s", 1.0)
    return bins, loads


def _worker_init():
    try:
        with open("/proc/self/oom_score_adj", "w") as fh:
            fh.write("1000")
    except OSError:
        pass


def _run_unit(job_id, unit):
    t0 = time.time()
    rows = job_module(job_id).run(unit)
    wall = time.time() - t0
    for r in rows:
        r.setdefault("uid", unit["uid"])
        r["unit_wall_s"] = round(wall, 3)
    return unit["uid"], rows, wall


def _rss_gb():
    self_kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    child_kb = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    return round(self_kb / 2**20, 3), round(child_kb / 2**20, 3)


def _read_done(path):
    done = set()
    if os.path.exists(path):
        for line in open(path):
            line = line.strip()
            if line:
                try:
                    done.add(json.loads(line)["uid"])
                except (ValueError, KeyError):
                    pass
    return done


def main(cfg):
    t_start = time.time()
    out = cfg["out"]
    os.makedirs(out, exist_ok=True)
    job_id = cfg["job"]
    mod = job_module(job_id)
    all_units = mod.units(cfg.get("job_cfg", {}))
    uids = [u["uid"] for u in all_units]
    assert len(set(uids)) == len(uids), "duplicate unit ids"
    n_shards, shard = int(cfg.get("n_shards", 1)), int(cfg.get("shard", 0))
    mine = lpt_shards(all_units, n_shards)[0][shard] if n_shards > 1 else \
        sorted(all_units, key=lambda u: (-u.get("est_s", 1.0), u["uid"]))
    if cfg.get("max_units"):
        mine = mine[: int(cfg["max_units"])]
    rows_f = os.path.join(out, "rows.jsonl")
    done = _read_done(rows_f) | set(cfg.get("skip_uids", []))
    for prev in cfg.get("resume_from", []):          # rows of an earlier attempt (mounted kernel output)
        done |= _read_done(prev)
    todo = [u for u in mine if u["uid"] not in done]
    workers = int(cfg.get("workers") or os.cpu_count() or 1)
    budget_s = float(cfg.get("budget_h", 11.0)) * 3600
    print(f"ECG_START job={job_id} shard={shard}/{n_shards} units={len(mine)} todo={len(todo)} "
          f"workers={workers} cpu={os.cpu_count()} code_sha={cfg.get('code_sha', '?')}", flush=True)

    stats = dict(done=0, failed=0, skipped_budget=0)
    stop_hb = threading.Event()

    def heartbeat():
        while not stop_hb.wait(float(cfg.get("hb_s", 300))):
            print(f"[hb] {time.strftime('%H:%M:%SZ', time.gmtime())} elapsed={time.time() - t_start:.0f}s "
                  f"done={stats['done']}/{len(todo)} failed={stats['failed']} rss_gb={_rss_gb()}", flush=True)

    threading.Thread(target=heartbeat, daemon=True).start()
    walls = []
    errors_f = os.path.join(out, "errors.jsonl")
    pending = list(todo)
    while pending and workers >= 1:
        broken = False
        ctx = __import__("multiprocessing").get_context("spawn")
        with cf.ProcessPoolExecutor(max_workers=workers, mp_context=ctx, initializer=_worker_init) as pool:
            futs, queue, skipped = {}, list(pending), []

            def submit_next():
                while queue and len(futs) < workers:
                    u = queue.pop(0)
                    if time.time() - t_start + 1.5 * u.get("est_s", 0) > budget_s:
                        stats["skipped_budget"] += 1
                        skipped.append(u)
                        continue
                    futs[pool.submit(_run_unit, job_id, u)] = u

            submit_next()
            while futs:
                fin, _ = cf.wait(list(futs), return_when=cf.FIRST_COMPLETED)
                for f in fin:
                    u = futs.pop(f)
                    try:
                        uid, rows, wall = f.result()
                    except cf.process.BrokenProcessPool:
                        broken = True
                        continue
                    except Exception as e:  # unit-level bug: keep going, but the shard fails loudly
                        stats["failed"] += 1
                        tb = "".join(traceback.format_exception(type(e), e, e.__traceback__))
                        print(f"ECG_UNIT_ERROR {u['uid']}\n{tb}", flush=True)
                        with open(errors_f, "a") as fh:
                            fh.write(json.dumps(dict(uid=u["uid"], error=tb[-4000:])) + "\n")
                        pending.remove(u)
                        continue
                    with open(rows_f, "a") as fh:
                        for r in rows:
                            r.setdefault("job", job_id)
                            r["code_sha"] = cfg.get("code_sha", "?")
                            fh.write(json.dumps(r, default=float) + "\n")
                    walls.append(dict(uid=uid, wall_s=round(wall, 3), est_s=u.get("est_s")))
                    stats["done"] += 1
                    pending.remove(u)
                if broken:
                    break
                submit_next()
            if not broken:
                pending = skipped  # only budget-skipped units remain; a re-push resumes them
                break
        if broken:
            workers //= 2
            print(f"ECG_POOL_BROKEN (OOM?) -> retry {len(pending)} units with {workers} workers", flush=True)
    stop_hb.set()
    left = [u["uid"] for u in pending]
    meta = dict(job=job_id, shard=shard, n_shards=n_shards, units=len(mine), done_now=stats["done"],
                done_before=len(mine) - len(todo), failed=stats["failed"], remaining=left,
                wall_s=round(time.time() - t_start, 1), rss_gb=_rss_gb(), workers_final=workers,
                code_sha=cfg.get("code_sha"), git=cfg.get("git"), host=dict(cpu=os.cpu_count(),
                python=platform.python_version(), machine=platform.machine()),
                versions=_versions(), unit_walls=walls)
    if left:
        print(f"ECG_PARTIAL remaining={len(left)} (budget/pool)", flush=True)
    with open(os.path.join(out, "meta.json.tmp"), "w") as fh:
        json.dump(meta, fh, indent=1)
    os.replace(os.path.join(out, "meta.json.tmp"), os.path.join(out, "meta.json"))
    if stats["failed"]:
        print(f"ECG_JOB_FAILED units_failed={stats['failed']}", flush=True)
        return 2
    print(f"ECG_DONE job={job_id} shard={shard} wall={meta['wall_s']}s", flush=True)
    return 0


def _versions():
    v = {}
    for m in ("numpy", "scipy", "sklearn", "torch", "tabpfn"):
        try:
            v[m] = importlib.import_module(m).__version__
        except Exception:
            pass
    return v


if __name__ == "__main__":
    sys.exit(main(json.loads(sys.argv[1])))

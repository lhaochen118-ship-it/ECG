"""Run independent units in parallel over every visible GPU (owner rule 2026-12-13: L4 x4 = 4 x 24 GB = 96 GB).

One worker process per GPU, each pinned with CUDA_VISIBLE_DEVICES *before* torch/CUDA is imported (spawn context),
so each process sees exactly one device and gets the whole 24 GB of it. Units are dispatched from one shared queue
in longest-first order (LPT), so a GPU that finishes early takes the next unit and the 4 GPUs stay busy. Rows are
appended to the output JSONL by the parent as they arrive (crash-safe, resumable: units already in the file are
skipped). Within a unit, use research_v2.lib.bsfallback to take the largest batch that fits on that GPU.

    from research_v2.lib.multigpu import run_units
    run_units(units, "research_v2.jobs.X.sim_x:run_unit", "out/dev.jsonl", key=lambda u: u["unit"], cost=lambda u: u["n"])

`worker` is a "module:function" string (importable in the child); the function takes one unit dict and returns a
row dict or a list of row dicts. Without GPUs it runs `cpu_workers` processes (default 1) on CPU.
"""
from __future__ import annotations

import importlib
import json
import multiprocessing as mp
import os
import subprocess
import time
import traceback


def gpu_ids() -> list:
    """Visible NVIDIA GPU ids (as CUDA_VISIBLE_DEVICES entries), without initialising CUDA in this process."""
    vis = os.environ.get("CUDA_VISIBLE_DEVICES")
    if vis is not None:
        ids = [v.strip() for v in vis.split(",") if v.strip()]
        return [] if not ids or ids[0] == "-1" else ids
    try:
        r = subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True, timeout=30)
        return [str(i) for i, line in enumerate(l for l in r.stdout.splitlines() if l.startswith("GPU "))]
    except (OSError, subprocess.SubprocessError):
        return []


def gpu_count() -> int:
    return len(gpu_ids())


def _worker(dev, worker, tasks, results):
    if dev is not None:
        os.environ["CUDA_VISIBLE_DEVICES"] = str(dev)
    mod, fn = worker.split(":")
    f = getattr(importlib.import_module(mod), fn)
    while True:
        item = tasks.get()
        if item is None:
            return
        i, unit = item
        t0 = time.time()
        try:
            out = f(unit)
            rows = out if isinstance(out, list) else [out]
            results.put((i, dev, rows, None, time.time() - t0))
        except Exception:  # one bad unit must not kill the device worker; it is recorded as a failure row
            results.put((i, dev, None, traceback.format_exc()[-2000:], time.time() - t0))


def run_units(units, worker, out_path, key, cost=None, cpu_workers=1, log=print):
    """Run all units not yet in out_path; returns (n_done, n_failed). Failure rows carry status='error'."""
    done = set()
    if os.path.exists(out_path):
        for line in open(out_path):
            line = line.strip()
            if line:
                r = json.loads(line)
                if r.get("status") != "error":
                    done.add(r.get("unit"))
    todo = [u for u in units if key(u) not in done]
    if cost is not None:
        todo.sort(key=cost, reverse=True)  # LPT: longest first
    ids = gpu_ids()
    n_gpu = len(ids)
    devs = ids if n_gpu else [None] * max(1, cpu_workers)
    log(f"multigpu: {len(todo)}/{len(units)} units to run on {n_gpu} GPU(s) / {len(devs)} worker(s)")
    if not todo:
        return 0, 0
    ctx = mp.get_context("spawn")
    tasks, results = ctx.Queue(), ctx.Queue()
    for i, u in enumerate(todo):
        tasks.put((i, u))
    for _ in devs:
        tasks.put(None)
    procs = [ctx.Process(target=_worker, args=(d, worker, tasks, results), daemon=True) for d in devs]
    for p in procs:
        p.start()
    n_ok = n_fail = 0
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "a") as fh:
        while n_ok + n_fail < len(todo):
            try:
                i, dev, rows, err, dt = results.get(timeout=60)
            except Exception:  # queue.Empty: check that workers are still alive
                if not any(p.is_alive() for p in procs):
                    log("multigpu: all workers exited early")
                    break
                continue
            if err is None:
                for r in rows:
                    r.setdefault("unit", key(todo[i]))
                    r.setdefault("device", dev)
                    fh.write(json.dumps(r) + "\n")
                n_ok += 1
            else:
                fh.write(json.dumps({"unit": key(todo[i]), "status": "error", "device": dev, "error": err}) + "\n")
                n_fail += 1
                log(f"multigpu: unit {key(todo[i])} failed on device {dev}")
            fh.flush()
    for p in procs:
        p.join(timeout=30)
    log(f"multigpu: done {n_ok}, failed {n_fail}")
    return n_ok, n_fail

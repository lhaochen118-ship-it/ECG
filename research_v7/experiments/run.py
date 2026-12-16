"""Generic V7 runner: python -m research_v7.experiments.run <JOB> <level> [workers]
Job registry maps JOB -> module (units(level), unit(u)). Resumable, append-only raw JSONL, failures kept,
screen output = one progress bar only (D-028). Full level requires a valid LOCK.json."""
from __future__ import annotations

import importlib
import sys
import time
import traceback
from multiprocessing import get_context
from pathlib import Path

from research_v7.common.core import ROOT, RawWriter, peak_mb, progress
from research_v7.common.lock import require

JOBS = {"X0-AUDIT": "x0_audit", "X1-CORRECTNESS": "x1_correctness", "X2-SYNTH": "x2_synthetic",
        "X3-DEV": "x3_development", "X4-CONFIRM": "x4_confirmation", "X5-VARIANTS": "x5_variants", "X6-FRESH": "x6_fresh"}


def _safe(a):
    mod, u = a
    m = importlib.import_module(f"research_v7.experiments.{mod}")
    t0 = time.time()
    try:
        rows = m.unit(u)
        rows = rows if isinstance(rows, list) else [rows]
        for r in rows:
            r.setdefault("status", "ok")
            r.setdefault("runtime_s", time.time() - t0)
            r.setdefault("peak_memory_mb", peak_mb())
    except Exception as e:                                         # never dropped
        rows = [dict(u, status="failed", error=f"{type(e).__name__}: {e}", tb=traceback.format_exc()[-2000:],
                     runtime_s=time.time() - t0)]
    return rows


def main(job, level, workers=4):
    mod = JOBS[job]
    jd = ROOT / "research_v7" / "results" / job
    if level == "full":
        require(jd)
    m = importlib.import_module(f"research_v7.experiments.{mod}")
    w = RawWriter(jd / "raw" / level / f"{job}.jsonl")
    done = w.done_keys(("test_id", "unit_id"))
    todo = [u for u in m.units(level) if (u["test_id"], u["unit_id"]) not in done]
    todo.sort(key=lambda u: -u.get("cost", 1))
    tot = len(todo)
    progress(0, tot, f"{job} {level}")
    if tot == 0:
        print()
        return
    with get_context("spawn").Pool(workers) as P:
        for i, rows in enumerate(P.imap_unordered(_safe, [(mod, u) for u in todo], chunksize=1), 1):
            for r in rows:
                r.update(job_id=job, level=level)
                w.write(r)
            progress(i, tot, f"{job} {level} {rows[0].get('test_id', '')}")
    print()


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 4)

"""CLI: python -m research_v5.experiments.run <JOB> <level> [workers]
Refuses to run unless the job's protocol lock verifies (C0-02). Raw rows -> results/<JOB>/raw/<level>/<test_id>.jsonl."""
from __future__ import annotations

import json
import os
import sys
import time
import warnings

warnings.filterwarnings("ignore", category=UserWarning)

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

from research_v5.common.core import ROOT, RoutedWriter, provenance, run_chunks, run_units  # noqa: E402
from research_v5.common.lock import require  # noqa: E402

RES = ROOT / "research_v5" / "results"


def main(job, level, workers=4):
    jd = RES / job
    require(jd)
    w = RoutedWriter(jd / "raw" / level)
    t0 = time.time()
    if job == "E1-DIRECT":
        from research_v5.experiments.e_jobs import direct_task, direct_tasks
        n = run_chunks(direct_task, direct_tasks(level), w, workers)
    elif job == "E1-E2E":
        from research_v5.experiments.e_jobs import crb_unit, e2e_units
        n = run_units(crb_unit, e2e_units(level), w, workers, key=("test_id", "design_id", "replicate_id"))
    elif job == "E2-CONTROLS":
        from research_v5.experiments.e_jobs import crb_unit, e2_units
        n = run_units(crb_unit, e2_units(level), w, workers, key=("test_id", "design_id", "replicate_id"))
    elif job == "E3-REAL":
        from research_v5.experiments.e3_real import unit, units
        n = run_units(unit, units(level), w, workers, key=("test_id", "design_id", "replicate_id"))
    elif job == "E3b-REAL":
        from research_v5.experiments.e3b_real import unit, units
        n = run_units(unit, units(level), w, workers, key=("test_id", "design_id", "replicate_id"))
    elif job == "P2-REAL":
        from research_v5.experiments.p2_real import unit, units
        n = run_units(unit, units(level), w, workers, key=("test_id", "design_id", "replicate_id"))
    elif job == "S2-REAL":
        from research_v5.experiments.s2_real import unit, units
        n = run_units(unit, units(level), w, workers, key=("test_id", "design_id", "replicate_id"))
    elif job == "P1-SIM":
        from research_v5.experiments.p_jobs import p_task, p_tasks
        n = run_chunks(p_task, p_tasks(level), w, workers)
    elif job == "S1-SIM":
        from research_v5.experiments.s_jobs import s_task, s_tasks
        n = run_chunks(s_task, s_tasks(level), w, workers)
    else:
        raise SystemExit(f"unknown job {job}")
    meta = dict(job=job, level=level, tasks_run=n, wall_s=time.time() - t0, workers=workers, **provenance())
    with open(jd / "raw" / level / "_runs.log", "a") as f:
        f.write(json.dumps(meta) + "\n")
    print(json.dumps(dict(job=job, level=level, tasks=n, wall_s=round(meta["wall_s"], 1))))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 4)

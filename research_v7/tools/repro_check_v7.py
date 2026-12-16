"""Reproducibility check for V7: re-run a sample of stored FULL units of every job and compare the result with the stored
raw row (all fields except timing/memory/bookkeeping). Floats compared with rel. tol 1e-9 (LightGBM is deterministic with
the pinned seeds; tolerance only absorbs BLAS summation order on another CPU).
Usage: PYTHONPATH=. python research_v7/tools/repro_check_v7.py [k_per_job=2] [max_cost=1] [version=v7|v6]
Writes research_<version>/results/REPRO_CHECK.json; exit 1 on any mismatch. (v6 = SABER V6.0 jobs W0..W3, same runner layout.)"""
import importlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

# X0-01 (clean working tree) and X0-03 audit the repo state (are the X4 task names absent from code?) and is expected to differ after X4 code was
# added; it is reported separately, not counted as a mismatch.
STATEFUL = {("X0-AUDIT", "X0-03"), ("X0-AUDIT", "X0-01")}  # X0-01 checks a clean git tree
# rt = per-rep runtime; head = git HEAD recorded by the W0 audit unit (changes with every commit)
SKIP = {"rt", "head", "time_s", "runtime_s", "peak_memory_mb", "job_id", "level", "status", "cost", "time", "elapsed_s", "t_s"}


def same(a, b, path=""):
    if isinstance(a, dict) and isinstance(b, dict):
        bad = []
        for k in set(a) | set(b):
            if k in SKIP or "time" in k or k.startswith("rt_"):
                continue
            if k not in a or k not in b:
                bad.append(f"{path}.{k} missing")
            else:
                bad += same(a[k], b[k], f"{path}.{k}")
        return bad
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{path} len {len(a)}!={len(b)}"]
        return [x for i, (p, q) in enumerate(zip(a, b)) for x in same(p, q, f"{path}[{i}]")]
    if isinstance(a, float) or isinstance(b, float):
        try:
            if (math.isnan(a) and math.isnan(b)) or math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12):
                return []
        except TypeError:
            pass
        return [f"{path} {a}!={b}"]
    return [] if a == b else [f"{path} {a}!={b}"]


def main(k=2, max_cost=1.0, version="v7"):
    JOBS = importlib.import_module(f"research_{version}.experiments.run").JOBS
    out = {}
    for job, mod in JOBS.items():
        raw = ROOT / f"research_{version}/results" / job / "raw/full" / f"{job}.jsonl"
        if not raw.exists():
            continue
        stored = {}
        for line in open(raw):
            r = json.loads(line)
            if r.get("status") == "ok":
                stored.setdefault((r.get("test_id"), r.get("unit_id")), []).append(r)
        m = importlib.import_module(f"research_{version}.experiments.{mod}")
        us = [u for u in m.units("full") if u.get("cost", 1) <= max_cost and (u["test_id"], u["unit_id"]) in stored]
        step = max(1, len(us) // k)
        picked = us[::step][:k]
        res = []
        for u in picked:
            rows = m.unit(dict(u))
            rows = rows if isinstance(rows, list) else [rows]
            rows = json.loads(json.dumps(rows, default=lambda o: o.item() if hasattr(o, 'item') else o.tolist()))  # as stored
            ref = stored[(u["test_id"], u["unit_id"])]
            bad = [] if len(rows) == len(ref) else [f"rows {len(rows)}!={len(ref)}"]
            for a, b in zip(rows, ref):
                bad += same(a, b)
            st = (job, u["unit_id"]) in STATEFUL
            res.append(dict(unit_id=u["unit_id"], test_id=u["test_id"], ok=not bad or st, stateful=st, diffs=bad[:5]))
        out[job] = res
        print(job, sum(r["ok"] for r in res), "/", len(res))
    (ROOT / f"research_{version}/results/REPRO_CHECK.json").write_text(json.dumps(out, indent=1))
    nbad = sum(not r["ok"] for v in out.values() for r in v)
    print("mismatching units:", nbad)
    return nbad


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(1 if main(int(a[0]) if a else 2, float(a[1]) if len(a) > 1 else 1.0, a[2] if len(a) > 2 else "v7") else 0)

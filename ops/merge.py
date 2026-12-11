"""merge: results/raw/<job>/<source>/{rows.jsonl,meta.json} -> results/<job>/{rows.jsonl,status.json}.

A source is either one complete local run ("local") or the set of Kaggle shards ("<job>-sKofN" directories).
A source is usable only if every meta.json says failed == 0 and remaining == [] (HMM-OPS-12); the shard set must be
complete (all K of N present). The job's reduce() decides the gate; status.json records provenance (code_sha set,
defaults hash set, sources, row count, UTC time) so a speculative result can be checked against its gate (D-003).
Usage: python ops/merge.py J1.2 [J1.3 ...]
"""
from __future__ import annotations

import glob
import json
import os
import re
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from experiments.jobs.common import defaults_hash  # noqa: E402
from experiments.runner import job_module  # noqa: E402


def _rows(path):
    out = []
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    pass                       # a torn last line from a killed session
    return out


def _source_ok(d):
    m = os.path.join(d, "meta.json")
    if not (os.path.exists(m) and os.path.exists(os.path.join(d, "rows.jsonl"))):
        return False, "missing meta/rows"
    meta = json.load(open(m))
    if meta.get("failed") or meta.get("remaining"):
        return False, f"failed={meta.get('failed')} remaining={len(meta.get('remaining') or [])}"
    return True, meta


def collect(job):
    base = os.path.join(ROOT, "results", "raw", job)
    shards = sorted(d for d in glob.glob(os.path.join(base, "*")) if os.path.isdir(d) and os.path.basename(d) != "local")
    if shards:
        # shard families: "<plan id>-sKofN" with the same prefix and N (e.g. J2.0cpu-s*of3, J2.2gpu-s0of1); every
        # COMPLETE family is used (a dropped / partial family is ignored), so a job re-planned on another machine
        # shape merges without mixing in leftovers.
        fams = {}
        for d in shards:
            m = re.search(r"^(.*)-s(\d+)of(\d+)$", os.path.basename(d))
            if m:
                fams.setdefault((m.group(1), int(m.group(3))), []).append(d)
        good = []
        for (pre, n), ds in sorted(fams.items()):
            ok = [d for d in ds if _source_ok(d)[0]]
            if len(ok) == n:
                good += ok
        if good:
            return [r for d in good for r in _rows(os.path.join(d, "rows.jsonl"))], [os.path.relpath(d, ROOT) for d in good]
    local = os.path.join(base, "local")
    if os.path.isdir(local):
        k, info = _source_ok(local)
        if k:
            return _rows(os.path.join(local, "rows.jsonl")), [os.path.relpath(local, ROOT)]
        raise SystemExit(f"{job}: local source not complete ({info})")
    raise SystemExit(f"{job}: no complete source under {os.path.relpath(base, ROOT)}")


def merge(job):
    mod = job_module(job)
    src_job = getattr(mod, "REDUCE_FROM", job)
    rows, sources = collect(src_job)
    out = os.path.join(ROOT, "results", job)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "rows.jsonl"), "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    res = mod.reduce(rows, {}) if hasattr(mod, "reduce") else {"result": "INFO"}
    res.setdefault("result", "INFO")
    res["provenance"] = dict(sources=sources, n_rows=len(rows), code_sha=sorted({str(r.get("code_sha")) for r in rows}),
                             defaults_hash_now=defaults_hash(),
                             defaults_hash_rows=sorted({r["defaults_hash"] for r in rows if "defaults_hash" in r}),
                             merged_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    with open(os.path.join(out, "status.json.tmp"), "w") as fh:
        json.dump(res, fh, indent=1, default=float)
    os.replace(os.path.join(out, "status.json.tmp"), os.path.join(out, "status.json"))
    print(f"{job}: {res.get('gate') or ''} {res['result']} rows={len(rows)}")
    return res


if __name__ == "__main__":
    for j in sys.argv[1:]:
        merge(j)

"""C0-06 protocol lock for VECTOR jobs: SHA-256 of the job protocol, frozen analysis script, registry/DGP JSON and ALL
VECTOR code the job imports (core/, baselines/, experiments/{common,dgp,<module>}.py) plus the frozen V6 betting CS,
written BEFORE any full raw result exists. run.py refuses a full run whose lock does not verify."""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
VEC = ROOT / "research_v7" / "vector"


def sha256_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def job_dir(job):
    return VEC / "results" / job


def _files(job, module, extra=()):
    d = job_dir(job)
    fs = [d / "protocol.md", d / "analysis.py", ROOT / "research_v6" / "common" / "betting_cs.py",
          VEC / "protocols" / "lock.py"]
    for g in ("core/*.py", "baselines/*.py", "protocols/*.json", "experiments/common.py", "experiments/dgp.py",
              "experiments/run.py", f"experiments/{module}.py", *[f"experiments/{e}.py" for e in extra]):
        fs += sorted(VEC.glob(g))
    out, seen = [], set()
    for f in fs:
        if f.exists() and f not in seen:
            out.append(f)
            seen.add(f)
    return out


def lock(job, module, allow_existing_raw=False, extra=()):
    d = job_dir(job)
    raw = d / "raw" / "full"
    if not allow_existing_raw and raw.exists() and any(raw.rglob("*.jsonl")):
        raise RuntimeError("full raw results already exist: lock must precede them")
    for need in ("protocol.md", "analysis.py"):
        if not (d / need).exists():
            raise RuntimeError(f"{need} must be written before locking")
    rec = dict(job=job, module=module, extra=list(extra), time=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               files={str(f.relative_to(ROOT)): sha256_file(f) for f in _files(job, module, extra)})
    (d / "LOCK.json").write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n")
    return rec


def verify(job):
    p = job_dir(job) / "LOCK.json"
    if not p.exists():
        return False, ["no LOCK.json"]
    rec = json.loads(p.read_text())
    bad = [rel for rel, h in rec["files"].items() if not (ROOT / rel).exists() or sha256_file(ROOT / rel) != h]
    bad += [str(f.relative_to(ROOT)) + " (new)" for f in _files(job, rec["module"], rec.get("extra", ()))
            if str(f.relative_to(ROOT)) not in rec["files"]]
    return (not bad), bad


if __name__ == "__main__":
    import sys
    if sys.argv[1] == "lock":
        print(json.dumps(lock(sys.argv[2], sys.argv[3], extra=tuple(sys.argv[4:])), indent=1)[:400])
    else:
        print(verify(sys.argv[2]))

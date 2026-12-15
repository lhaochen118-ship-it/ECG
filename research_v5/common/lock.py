"""C0-02 protocol lock: hash protocol + config + code before any raw result exists; runners refuse otherwise."""
from __future__ import annotations

import json
import time
from pathlib import Path

from research_v5.common.core import ROOT, sha256_file

V5 = ROOT / "research_v5"


def _globs(track):
    return ("common/*.py", f"track_{track.lower()}/*.py", f"experiments/{track.lower()}_*.py")


def _files(job_dir, track):
    job_dir = Path(job_dir).resolve()
    fs = [job_dir / "protocol.md", job_dir / "analysis.py", V5 / "protocol" / "global_config.json"]
    for g in _globs(track):
        fs += sorted(V5.glob(g))
    return [f for f in fs if f.exists()]


def lock(job_dir, track, allow_existing_raw=False):
    job_dir = Path(job_dir).resolve()
    raw = job_dir / "raw" / "full"
    if not allow_existing_raw and raw.exists() and any(raw.rglob("*.jsonl")):
        raise RuntimeError("full raw results already exist: lock must precede them")
    for need in ("protocol.md", "analysis.py"):
        if not (job_dir / need).exists():
            raise RuntimeError(f"{need} must be written before locking")
    rec = dict(track=track, time=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               files={str(f.relative_to(ROOT)): sha256_file(f) for f in _files(job_dir, track)})
    (job_dir / "LOCK.json").write_text(json.dumps(rec, indent=1, sort_keys=True))
    (job_dir / "protocol.sha256").write_text(sha256_file(job_dir / "protocol.md") + "  protocol.md\n")
    return rec


def verify(job_dir):
    job_dir = Path(job_dir).resolve()
    p = job_dir / "LOCK.json"
    if not p.exists():
        return False, ["no LOCK.json"]
    rec = json.loads(p.read_text())
    bad = []
    for rel, h in rec["files"].items():
        f = ROOT / rel
        if not f.exists() or sha256_file(f) != h:
            bad.append(rel)
    for f in _files(job_dir, rec["track"]):                       # a new code file added after the lock is also a change
        if str(f.relative_to(ROOT)) not in rec["files"]:
            bad.append(str(f.relative_to(ROOT)) + " (new)")
    return (not bad), bad


def require(job_dir):
    ok, bad = verify(job_dir)
    if not ok:
        raise RuntimeError(f"protocol lock check failed for {job_dir}: {bad}")

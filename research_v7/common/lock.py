"""C0-02 protocol lock for V7 (same contract as V5): hash protocol, analysis, global config and ALL V7 code
(common/, saber/, experiments/<job module>) before any full raw result exists."""
from __future__ import annotations

import json
import time
from pathlib import Path

from research_v7.common.core import ROOT, sha256_file

V7 = ROOT / "research_v7"


def _files(job_dir, module):
    job_dir = Path(job_dir).resolve()
    fs = [job_dir / "protocol.md", job_dir / "analysis.py", V7 / "protocol" / "global_config.json"]
    for g in ("common/*.py", "saberx/*.py", f"experiments/{module}.py"):
        fs += sorted(V7.glob(g))
    return [f for f in fs if f.exists()]


def lock(job_dir, module, allow_existing_raw=False):
    job_dir = Path(job_dir).resolve()
    raw = job_dir / "raw" / "full"
    if not allow_existing_raw and raw.exists() and any(raw.rglob("*.jsonl")):
        raise RuntimeError("full raw results already exist: lock must precede them")
    for need in ("protocol.md", "analysis.py"):
        if not (job_dir / need).exists():
            raise RuntimeError(f"{need} must be written before locking")
    rec = dict(module=module, time=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               files={str(f.relative_to(ROOT)): sha256_file(f) for f in _files(job_dir, module)})
    (job_dir / "LOCK.json").write_text(json.dumps(rec, indent=1, sort_keys=True))
    (job_dir / "protocol.sha256").write_text(sha256_file(job_dir / "protocol.md") + "  protocol.md\n")
    return rec


def verify(job_dir):
    job_dir = Path(job_dir).resolve()
    p = job_dir / "LOCK.json"
    if not p.exists():
        return False, ["no LOCK.json"]
    rec = json.loads(p.read_text())
    bad = [rel for rel, h in rec["files"].items() if not (ROOT / rel).exists() or sha256_file(ROOT / rel) != h]
    bad += [str(f.relative_to(ROOT)) + " (new)" for f in _files(job_dir, rec["module"])
            if str(f.relative_to(ROOT)) not in rec["files"]]
    return (not bad), bad


def require(job_dir):
    ok, bad = verify(job_dir)
    if not ok:
        raise RuntimeError(f"protocol lock check failed for {job_dir}: {bad}")

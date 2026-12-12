"""Provenance + result rows for research_v1 (RESULT_SCHEMA.json; runbook §17, G0-A-07).

Every result row carries commit, code hash, config hash, data/split hashes, environment hash.
`write_rows` refuses a row with a missing required field (G0-A-07: no result without provenance).
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # repo root
RV1 = ROOT / "research_v1"
SCHEMA = json.loads((RV1 / "agent_runbook" / "RESULT_SCHEMA.json").read_text())
REQUIRED = SCHEMA["required_fields"]
STATUS = set(SCHEMA["status_values"]) | {"ROW"}      # ROW = raw measurement, verdict made at job level


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_json(obj) -> str:
    return sha256_bytes(json.dumps(obj, sort_keys=True, default=str).encode())


def sha256_array(*arrays) -> str:
    import numpy as np
    h = hashlib.sha256()
    for a in arrays:
        a = np.ascontiguousarray(a)
        h.update(str(a.dtype).encode() + str(a.shape).encode())
        h.update(a.tobytes() if a.dtype != object else repr(a.tolist()).encode())
    return h.hexdigest()


def commit_sha() -> str:
    try:
        return subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()
    except Exception:
        return "unknown"


def tree_dirty() -> bool:
    try:
        out = subprocess.check_output(["git", "-C", str(ROOT), "status", "--porcelain", "--", "ecl", "bench",
                                       "research_v1/lib", "research_v1/jobs"], text=True)
        return bool(out.strip())
    except Exception:
        return True


def code_hash(paths=("ecl", "bench", "research_v1/lib")) -> str:
    """Hash of tracked source content (not git metadata): detects uncommitted edits."""
    h = hashlib.sha256()
    for rel in paths:
        for p in sorted((ROOT / rel).rglob("*.py")):
            h.update(str(p.relative_to(ROOT)).encode())
            h.update(p.read_bytes())
    return h.hexdigest()


def environment() -> dict:
    import importlib.metadata as md
    pk = {}
    for name in ["numpy", "scipy", "scikit-learn", "pandas", "torch", "tabicl", "tabpfn", "catboost", "lightgbm",
                 "xgboost", "pytabkit", "openml", "statsmodels"]:
        try:
            pk[name] = md.version(name)
        except md.PackageNotFoundError:
            pk[name] = None
    env = dict(python=sys.version.split()[0], platform=platform.platform(), machine=platform.machine(),
               cpu_count=os.cpu_count(), packages=pk,
               threads={k: os.environ.get(k) for k in ["OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"]})
    try:
        import numpy as np
        cfg = np.show_config(mode="dicts")
        env["blas"] = cfg.get("Build Dependencies", {}).get("blas", {}).get("name")
    except Exception:
        env["blas"] = None
    try:
        import torch
        env["cuda"] = torch.version.cuda if torch.cuda.is_available() else None
        env["gpu"] = torch.cuda.get_device_name(0) if torch.cuda.is_available() else None
    except Exception:
        env["cuda"] = env["gpu"] = None
    return env


def environment_hash() -> str:
    lock = RV1 / "environment.lock"
    return sha256_file(lock) if lock.exists() else sha256_json(environment())


def peak_ram_mb() -> float:
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def base_row(job_id, direction_id, test_case_id, hypothesis_id, **kw) -> dict:
    row = {k: None for k in REQUIRED}
    row.update(job_id=job_id, direction_id=direction_id, test_case_id=test_case_id, hypothesis_id=hypothesis_id,
               commit_sha=commit_sha(), code_hash=code_hash(), environment_hash=environment_hash(),
               peak_vram_mb=0.0, status="ROW")
    row.update(kw)
    return row


def write_rows(path, rows, allow_null=("baseline_value", "effect", "ci_low", "ci_high", "checkpoint_hash",
                                        "notes", "peak_vram_mb")):
    """Append rows as JSONL; refuse incomplete provenance."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a") as f:
        for r in rows:
            miss = [k for k in REQUIRED if k not in r or (r[k] is None and k not in allow_null)]
            if miss:
                raise ValueError(f"row missing provenance fields {miss}: {r.get('test_case_id')}")
            if r["status"] not in STATUS:
                raise ValueError(f"bad status {r['status']}")
            f.write(json.dumps(r, default=float) + "\n")

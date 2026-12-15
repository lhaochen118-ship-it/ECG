"""V5.1 shared harness: seeds, exact CP bounds, gain normalisation, provenance, append-only raw writer, hashing."""
from __future__ import annotations

import hashlib
import json
import os
import pickle
import platform
import resource
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from scipy.stats import beta

ROOT = Path(__file__).resolve().parents[2]
MASTER_SEED = 51_000_000      # V5.1, registered in protocol/global_config.json


# ------------------------------------------------------------------ seeds (spec §2.1)
def seed_of(master_seed, track, test_id, replicate_id, extra=""):
    token = f"{master_seed}|{track}|{test_id}|{replicate_id}|{extra}".encode()
    return int.from_bytes(hashlib.sha256(token).digest()[:8], "little")


def make_rng(master_seed, track, test_id, replicate_id, extra=""):
    return np.random.default_rng(seed_of(master_seed, track, test_id, replicate_id, extra))


# ------------------------------------------------------------------ exact CIs (spec §2.2)
def cp_upper(k, n, level=0.95):
    """One-sided exact Clopper-Pearson upper bound for a rate."""
    if n <= 0:
        return float("nan")
    return 1.0 if k >= n else float(beta.ppf(level, k + 1, n - k))


def cp_lower(k, n, level=0.95):
    if n <= 0:
        return float("nan")
    return 0.0 if k <= 0 else float(beta.ppf(1 - level, k, n - k + 1))


# ------------------------------------------------------------------ gain normalisation (guide §3)
def normalize_gain(D, margin, lower_bound):
    """D >= -lower_bound; null E[D] <= margin -> Z = (D - margin)/(B + margin) >= -1."""
    denom = float(lower_bound) + float(margin)
    if not denom > 0 or not np.isfinite(denom):
        raise ValueError("invalid lower-bound / margin combination")
    z = (np.asarray(D, float) - margin) / denom
    if not np.all(np.isfinite(z)):
        raise ValueError("non-finite Z")
    if z.size and np.min(z) < -1.0 - 1e-10:
        raise ValueError("proved lower bound is violated: Z < -1")
    return np.maximum(z, -1.0)


# ------------------------------------------------------------------ hashing
def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(p):
    return sha256_bytes(Path(p).read_bytes())


def hash_array(a):
    a = np.ascontiguousarray(np.asarray(a))
    return sha256_bytes(a.tobytes() + str(a.dtype).encode() + str(a.shape).encode())


def hash_model(m):
    return sha256_bytes(pickle.dumps(m, protocol=4))


# ------------------------------------------------------------------ provenance / resources
def code_sha():
    try:
        return subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True,
                              timeout=10).stdout.strip() or "unknown"
    except Exception:
        return "unknown"


def peak_mb():
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return r / 1024.0 if sys.platform != "darwin" else r / 2 ** 20


def provenance():
    import importlib
    v = {}
    for m in ("numpy", "scipy", "sklearn", "lightgbm", "pandas"):
        try:
            v[m] = importlib.import_module(m).__version__
        except Exception:
            v[m] = None
    return dict(time=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), python=platform.python_version(),
                platform=platform.platform(), cpu=os.cpu_count(), code_sha=code_sha(), packages=v,
                threads={k: os.environ.get(k) for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")})


def protocol_hash(test_dir):
    p = Path(test_dir) / "protocol.md"
    return sha256_file(p) if p.exists() else None


class RawWriter:
    """Append-only JSONL; never rewrites; every failure is a row (status='failed', failure_reason)."""

    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def done_keys(self, key=("test_id", "replicate_id")):
        if not self.path.exists():
            return set()
        out = set()
        for l in open(self.path):
            r = json.loads(l)
            out.add(tuple(r.get(k) for k in key))
        return out

    def write(self, row):
        with open(self.path, "a") as f:
            f.write(json.dumps(row, default=_json_default) + "\n")


def _json_default(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, np.bool_):
        return bool(o)
    return str(o)


def run_units(fn, units, writer, workers=1, key=("test_id", "replicate_id")):
    """Resumable; one row per unit; exceptions become failed rows (never dropped)."""
    import traceback
    done = writer.done_keys(key)
    todo = [u for u in units if tuple(u[k] for k in key) not in done]
    if workers <= 1:
        for u in todo:
            writer.write(_safe(fn, u))
        return len(todo)
    from multiprocessing import get_context
    with get_context("spawn").Pool(workers) as P:
        for row in P.imap_unordered(_safe_star, [(fn, u) for u in todo], chunksize=1):
            writer.write(row)
    return len(todo)


def _safe_star(a):
    return _safe(*a)


def _safe(fn, u):
    import traceback
    t0 = time.time()
    try:
        r = fn(u)
        r.setdefault("status", "ok")
    except Exception as e:
        r = dict(status="failed", failure_reason=repr(e)[:500], traceback=traceback.format_exc()[-1500:])
    base = {k: v for k, v in u.items() if not callable(v)}
    base.update(r)
    base.setdefault("runtime_s", time.time() - t0)
    base.setdefault("peak_memory_mb", peak_mb())
    return base


def run_chunks(fn, tasks, writer, workers=1, key=("test_id", "design_id", "replicate_id")):
    """Like run_units, but fn(task) returns a LIST of rows (a chunk of replicates). Resumable at row level:
    a task whose rows are all present is skipped. A failing chunk writes one failed row per replicate."""
    import traceback
    done = writer.done_keys(key)
    todo = [t for t in tasks if not all(tuple(r[k] for k in key) in done for r in t["expected_keys"])]
    def _handle(rows):
        for r in rows:
            writer.write(r)
    if workers <= 1:
        for t in todo:
            _handle(_safe_chunk(fn, t))
        return len(todo)
    from multiprocessing import get_context
    with get_context("spawn").Pool(workers) as P:
        for rows in P.imap_unordered(_safe_chunk_star, [(fn, t) for t in todo], chunksize=1):
            _handle(rows)
    return len(todo)


def _safe_chunk_star(a):
    return _safe_chunk(*a)


def _safe_chunk(fn, t):
    import traceback
    t0 = time.time()
    try:
        rows = fn(t)
        for r in rows:
            r.setdefault("status", "ok")
    except Exception as e:
        rows = [dict(r, status="failed", failure_reason=repr(e)[:500], traceback=traceback.format_exc()[-1500:])
                for r in t["expected_keys_rows"]]
    el = time.time() - t0
    for r in rows:
        r.setdefault("chunk_runtime_s", el)
        r.setdefault("peak_memory_mb", peak_mb())
    return rows


class RoutedWriter:
    """Append-only raw writer that routes each row to <dir>/<test_id>.jsonl (spec: raw/<test_id>.jsonl)."""

    def __init__(self, d):
        self.dir = Path(d)
        self.dir.mkdir(parents=True, exist_ok=True)

    def done_keys(self, key):
        out = set()
        for p in self.dir.glob("*.jsonl"):
            for l in open(p):
                r = json.loads(l)
                out.add(tuple(r.get(k) for k in key))
        return out

    def write(self, row):
        with open(self.dir / f"{row.get('test_id', 'unknown')}.jsonl", "a") as f:
            f.write(json.dumps(row, default=_json_default) + "\n")

    def rows(self):
        out = []
        for p in sorted(self.dir.glob("*.jsonl")):
            out += [json.loads(l) for l in open(p)]
        return out

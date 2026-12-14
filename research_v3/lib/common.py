"""research_v3 shared helpers: Wilson UPPER-bound calibration, provenance, peak RSS, append-only JSONL pool runner."""
import hashlib, json, os, platform, resource, subprocess, sys, time, traceback
from multiprocessing import get_context
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]


def wilson(k, n, z=1.959963984540054):
    if n == 0: return (float("nan"), float("nan"))
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def calibrated(k, n, alpha=.05):
    """V3.0 rule: calibration claimed only if the Wilson 95% UPPER bound <= alpha."""
    return wilson(k, n)[1] <= alpha


def rss_peak_mb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def provenance():
    try: sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except Exception: sha = ""
    pk = {}
    for m in ("numpy", "scipy", "sklearn", "lightgbm", "pandas", "torch"):
        try: pk[m] = __import__(m).__version__
        except Exception: pk[m] = None
    h = hashlib.sha256()
    for f in sorted((ROOT / "research_v3").rglob("*.py")): h.update(f.read_bytes())
    return dict(git=sha, code_sha256=h.hexdigest()[:16], python=platform.python_version(), packages=pk,
                machine=platform.machine(), cpus=os.cpu_count(), host=os.environ.get("KAGGLE_KERNEL_RUN_TYPE", "local"))


def paired_ci(x, B=10000, seed=0):
    """Mean and 95% percentile-bootstrap CI of paired differences x (e.g. log-ratios per unit)."""
    x = np.asarray(x, float); rng = np.random.default_rng(seed)
    bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return float(x.mean()), float(np.quantile(bs, .025)), float(np.quantile(bs, .975))


def _safe(args):
    fn, u = args
    t0 = time.time()
    try: r = fn(u); r.setdefault("status", "ROW")
    except Exception as e:
        r = {"status": "IMPLEMENTATION_FAILURE", "error": repr(e), "traceback": traceback.format_exc()[-1500:]}
    r["wall_s"] = time.time() - t0; r["unit"] = list(u); r["rss_peak_mb"] = rss_peak_mb(); return r


def run_pool(fn, units, out, workers=4, fresh=True, quiet=True):
    """Append-only, resumable. fresh=True: one process per unit (isolated RSS peak)."""
    out = Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    done = {json.dumps(json.loads(l)["unit"]) for l in open(out)} if out.exists() else set()
    U = [u for u in units if json.dumps(list(u)) not in done]
    n_fail = 0
    with get_context("spawn").Pool(workers, maxtasksperchild=1 if fresh else None) as P, open(out, "a") as f:
        for r in P.imap_unordered(_safe, [(fn, u) for u in U]):
            f.write(json.dumps(r) + "\n"); f.flush()
            n_fail += r["status"] != "ROW"
            if r["status"] != "ROW" or not quiet: print("UNIT", r["unit"], r["status"], r.get("error", "")[:200], flush=True)
    print(f"RUN_DONE {out.name} new={len(U)} failures={n_fail}", flush=True)
    return n_fail

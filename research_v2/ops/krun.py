"""krun — run one job on Kaggle under the owner's queue rules (2026-12-13), on top of research_v1/ops/kpush.py.

Rules:
  1. Accounts with L4 x4 (gpu_caps.json value starts with "shape:NvidiaL4") are tried first, on L4 x4; the job code
     must use all 4 GPUs (research_v2/lib/multigpu.py) and the batch-size ladder (research_v2/lib/bsfallback.py).
     If a push stays QUEUED > 20 min: confirm it is still QUEUED, delete it, push again. After 3 such attempts on one
     account, move to the next account.
  2. Accounts without L4 x4 run on RTX PRO 6000 with the same rule and a 40 min queue limit.
  Before any push: every bundled .py must compile and the --precheck command (a local smoke of the job) must exit 0.
  A kernel that ERRORs is not re-pushed elsewhere (it is a code problem, not a queue problem): fix, re-check, rerun.
  Only kernels named ecg-* that this script pushed are ever deleted, and only while QUEUED.

  python research_v2/ops/krun.py <job_slug> <entry.py> [--accounts e13,e12,...] [--datasets a,b] [--data f1,f2]
        [--args '...'] [--pip p1,p2] [--precheck 'python ...'] [--dest DIR]
Progress lines carry aliases only.
"""
from __future__ import annotations

import argparse
import compileall
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "research_v1", "ops"))
import kpush  # noqa: E402

CAPS = os.path.join(HERE, "gpu_caps.json")
L4_LIMIT_S, RTX_LIMIT_S, ATTEMPTS, POLL_S = 20 * 60, 40 * 60, 3, 60
TERMINAL = ("COMPLETE", "ERROR", "CANCEL_ACKNOWLEDGED", "CANCELLED", "CANCEL_REQUESTED")


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def caps():
    return json.load(open(CAPS)) if os.path.exists(CAPS) else {}


def plan(accounts):
    """L4 x4 accounts first (in the given order), then RTX accounts."""
    c = caps()
    l4 = [a for a in accounts if str(c.get(a, "")).startswith("shape:NvidiaL4")]
    return [(a, c[a], L4_LIMIT_S) for a in l4] + [(a, "rtx", RTX_LIMIT_S) for a in accounts if a not in l4]


def has_datasets(a, datasets):
    if not datasets:
        return True
    rc, out = kpush.kg(a, "datasets", "list", "--mine", "--page-size", "100")
    mine = set(re.findall(r"/(ecg-[a-z0-9-]+)", out))
    return rc == 0 and all(d in mine for d in datasets)


def precheck(cmd):
    for d in kpush.BUNDLE_DIRS:
        if not compileall.compile_dir(os.path.join(ROOT, d), quiet=1, force=False):
            log(f"precheck: compile error under {d}")
            return False
    if cmd:
        r = subprocess.run(cmd, shell=True, cwd=ROOT)
        if r.returncode != 0:
            log(f"precheck: '{cmd}' exited {r.returncode}")
            return False
    log("precheck: OK")
    return True


def delete_if_queued(a, job):
    if kpush.status(a, job) != "QUEUED":
        return False
    slug = "ecg-" + re.sub(r"[^a-z0-9-]", "-", job.lower())
    rc, _ = kpush.kg(a, "kernels", "delete", f"{kpush.accounts()[a]['user']}/{slug}", "-y")
    return rc == 0


def run(job, entry, accounts, datasets=(), data=(), args=(), pips=(), pre="", dest=None):
    if not precheck(pre):
        return "PRECHECK_FAILED", None
    for a, gpu, limit in plan(accounts):
        if not has_datasets(a, datasets):
            log(f"{a}: missing datasets {list(datasets)}, skip")
            continue
        own = kpush.accounts()[a]["user"]
        for attempt in range(1, ATTEMPTS + 1):
            ok = kpush.push(a, job, entry, gpu, False, list(data), list(args), list(pips),
                            [f"{own}/{d}" for d in datasets])
            if not ok:
                log(f"{a}: push failed (attempt {attempt})")
                continue
            t0, s = time.time(), "QUEUED"
            log(f"{a}: pushed {gpu} attempt {attempt}, queue limit {limit // 60} min")
            while s == "QUEUED" or s.startswith("UNKNOWN"):
                time.sleep(POLL_S)
                s = kpush.status(a, job)
                if time.time() - t0 > limit and (s == "QUEUED" or s.startswith("UNKNOWN")):
                    s = "QUEUED" if kpush.status(a, job) == "QUEUED" else s
                    break
            if s == "QUEUED":
                gone = delete_if_queued(a, job)
                log(f"{a}: QUEUED > {limit // 60} min, deleted={gone} (attempt {attempt})")
                if not gone:  # it started between the two checks: follow it
                    s = kpush.status(a, job)
                else:
                    continue
            log(f"{a}: {s} after {int(time.time() - t0)} s in queue")
            while s not in TERMINAL and time.time() - t0 < 13 * 3600:  # Kaggle caps a session at 12 h
                time.sleep(POLL_S)
                s = kpush.status(a, job)
            log(f"{a}: {s}, total {int(time.time() - t0)} s")
            if dest:
                kpush.pull(a, job, dest)
                log(f"{a}: pulled to {dest}")
            return s, a
        log(f"{a}: {ATTEMPTS} attempts without a start, next account")
    return "NO_ACCOUNT_STARTED", None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job")
    ap.add_argument("entry")
    ap.add_argument("--accounts", default="e13,e12,e11,e10,e09,e08")
    ap.add_argument("--datasets", default="")
    ap.add_argument("--data", default="")
    ap.add_argument("--args", default="")
    ap.add_argument("--pip", default="")
    ap.add_argument("--precheck", default="")
    ap.add_argument("--dest", default=None)
    o = ap.parse_args()
    sp = lambda x: [p for p in x.split(",") if p]  # noqa: E731
    s, a = run(o.job, o.entry, sp(o.accounts), sp(o.datasets), sp(o.data), o.args.split() if o.args else [],
               sp(o.pip), o.precheck, o.dest)
    log(f"RESULT {o.job} {s} {a}")
    sys.exit(0 if s == "COMPLETE" else 1)


if __name__ == "__main__":
    main()

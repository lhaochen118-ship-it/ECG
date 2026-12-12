"""kq — ECG Kaggle orchestrator (CPU + RTX PRO 6000), one process, durable state, no secrets in the repo.

Inherited rules (IDs: knowledge/experience_faults, knowledge/quy_tac_van_hanh/01_GPU_CPU_KAGGLE.md):
  * accounts: tokens only in the scratchpad TSV (user<TAB>token<TAB>kind<TAB>role), never in env dumps, files
    of the repo, logs or memory; repo copies carry aliases e01.. only                          [QL-A31, QL-A55]
  * slots: <= 2 GPU + 5 CPU per account; fill the first account before the next; push a new job the moment a
    slot frees (one cycle = 30 s); slot counts re-synced from Kaggle at start and every 20 min INCLUDING
    kernels of other projects on shared accounts (never touched, only counted)              [T6, T7, QL-A59]
  * "Maximum batch ... session count" -> account cools 300 s, not an attempt of the job      [QL-A59]
  * API calls >= 1.6 s apart (process-wide), 429 -> 90 s pause; status parsed ONLY from
    'has status "KernelWorkerStatus.X"'; UNKNOWN is never destructive                       [QL-A49, QL-B10]
  * push succeeded only if the CLI says "successfully pushed"                                [QL-A16]
  * GPU: e01/e02 -> NvidiaTeslaT4 (secrets kinds "CPU+T4", owner 2026-12-12); others RTX: machine_shape NvidiaRtxPro6000 + competition_sources [generalist-gaming-agent], internet off,
    GPU guard is the first statement of the kernel (ECG_NO_GPU -> INFRA re-push)            [QL-A17..A20]
  * queue: RTX surely-QUEUED > 60 min -> cancel (delete OUR kernel), code check, re-push; 5 such failures on
    one account -> avoid that account (MOVE-ACC). CPU surely-QUEUED > 25 min -> same; the account is marked
    cpu_bad (QR-A01: CPU queues on RTX-entered accounts may stall for hours)                [rule 4, QR-A01]
  * failures: INFRA (no output, NO_GPU, external cancel) -> re-push; CODE (Traceback / ECG_JOB_FAILED / rc!=0
    after ECG_START) -> NEEDS_FIX, never re-pushed blindly; OOM -> NEEDS_FIX                 [QL-A20, QL-A27]
  * a re-push of a budget-partial shard resumes: the previous attempt's rows travel back in the bundle and are
    pre-loaded into out/rows.jsonl, so finished units are skipped and the output is complete  [HMM-OPS-52]
  * download verified: out/meta.json + rows.jsonl must exist, every attempt in its own dir  [QR-A02, QL-A42]
  * kernel script < 900 KB (Kaggle limit ~1 MiB), code+assets as base64 tar in the script     [QL-A33]
  * state: atomic JSON in a durable dir (scratchpad, survives container restarts), single-instance lock,
    events.log; ops/state_anon.json (aliases only) is the repo copy                         [QL-A57]
  * DAG: a job runs when its deps are DONE and their gates PASS; jobs marked "spec" may run speculatively
    before the gate is known, results are accepted only if the gate later PASSes with the same code_sha and
    defaults hash (ops/merge.py checks), else they are discarded                            [T10, D-003]
Usage:
  python ops/kq.py loop  ops/plan.json      # orchestrate until every job is final
  python ops/kq.py once  ops/plan.json      # one cycle (sync, poll, push, merge)
  python ops/kq.py status                   # table from the state file (aliases)
  python ops/kq.py sync                     # print real slot usage per account (incl. foreign kernels)
"""
from __future__ import annotations

import base64
import fcntl
import glob
import io
import json
import os
import re
import subprocess
import sys
import tarfile
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCR = os.environ.get("ECG_SCRATCH", "/tmp/claude-0/s/964419559422/scratchpad")
ACC_FILE = os.environ.get("ECG_ACC_FILE", os.path.join(SCR, "secrets", "accounts.tsv"))
WORK = os.environ.get("ECG_WORK", os.path.join(SCR, "kqwork"))
STATE = os.path.join(WORK, "state.json")
EVLOG = os.path.join(WORK, "events.log")
ANON_STATE = os.path.join(ROOT, "ops", "state_anon.json")
PREFIX = "ecg-"                     # every kernel of this project; anything else is foreign and never touched
GAP = float(os.environ.get("ECG_API_GAP", "1.6"))
MAXG, MAXC = 2, 5
Q_TIMEOUT = {"rtx": 60 * 60, "t4": 60 * 60, "cpu": 25 * 60}   # rtx 35 -> 60 min (owner, 2026-12-12)
MAX_TRIES_PER_ACC = 5
SCRIPT_LIMIT = 900_000
SYNC_EVERY = 20 * 60
BUNDLE_DIRS = ("ecl", "bench", "experiments", "configs")
BUNDLE_FILES = ("bench/datasets_manifest.json",)
_last = [0.0]
_lock = threading.Lock()


# ----------------------------------------------------------------------------------------------- utilities
def ev(msg):
    os.makedirs(WORK, exist_ok=True)
    line = time.strftime("%Y-%m-%dT%H:%M:%SZ ", time.gmtime()) + msg
    print(line, flush=True)
    with open(EVLOG, "a") as fh:
        fh.write(line + "\n")


def kg(token, *args, timeout=180):
    """One Kaggle CLI call behind the global gap. 429 -> wait 90 s, retry (max 3). Token only in the child env."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("KAGGLE_")}
    env["KAGGLE_API_TOKEN"] = token
    rc, out = 1, ""
    for _ in range(4):
        with _lock:
            w = _last[0] + GAP - time.time()
            if w > 0:
                time.sleep(w)
            try:
                r = subprocess.run(["kaggle", *args], capture_output=True, text=True, timeout=timeout, env=env)
                out, rc = r.stdout + r.stderr, r.returncode
            except subprocess.TimeoutExpired:
                out, rc = "TIMEOUT", 124
            _last[0] = time.time()
        if "429" in out or "Too Many Requests" in out:
            ev("429 from Kaggle: pause 90 s")
            time.sleep(90)
            continue
        break
    return rc, out.replace(token, "<tok>")


def parse_status(out):
    m = re.search(r'has status "KernelWorkerStatus\.([A-Z_]+)"', out)
    return m.group(1) if m else "UNKNOWN"


def accounts():
    accs = []
    with open(ACC_FILE) as fh:
        for i, line in enumerate(l for l in fh if l.strip() and not l.startswith("#")):
            p = line.rstrip("\n").split("\t")
            accs.append(dict(alias=f"e{i + 1:02d}", user=p[0], token=p[1], kinds=p[2] if len(p) > 2 else "CPU+GPU",
                             role=p[3] if len(p) > 3 else "primary"))
    if not accs:
        sys.exit("no accounts: refuse to run with 0 accounts (QL-A57)")
    return accs


def alias_map(accs):
    return {a["user"]: a["alias"] for a in accs}


def anon_text(t, accs):
    for a in accs:
        t = t.replace(a["user"], a["alias"])
    return t


class State:
    def __init__(self):
        self.d = json.load(open(STATE)) if os.path.exists(STATE) else {"jobs": {}, "acc": {}, "ledger": []}

    def job(self, jid):
        return self.d["jobs"].setdefault(jid, {"status": "TODO", "attempts": []})

    def acc(self, alias):
        return self.d["acc"].setdefault(alias, {"cool_until": 0, "fails": {}, "cpu_bad": False, "foreign": {}})

    def save(self, accs):
        os.makedirs(WORK, exist_ok=True)
        with open(STATE + ".tmp", "w") as fh:
            json.dump(self.d, fh, indent=1)
        os.replace(STATE + ".tmp", STATE)
        anon = json.loads(anon_text(json.dumps(self.d), accs))
        with open(ANON_STATE + ".tmp", "w") as fh:
            json.dump(anon, fh, indent=1, sort_keys=True)
        os.replace(ANON_STATE + ".tmp", ANON_STATE)


def slug(jid):
    return (PREFIX + re.sub(r"[^a-z0-9-]", "-", jid.lower())).strip("-")[:50]


def git_sha():
    try:
        sha = subprocess.check_output(["git", "-C", ROOT, "rev-parse", "--short=10", "HEAD"], text=True).strip()
        dirty = subprocess.call(["git", "-C", ROOT, "diff", "--quiet", "--", *BUNDLE_DIRS]) != 0
        return sha + ("-dirty" if dirty else "")
    except Exception:
        return "nogit"


# ----------------------------------------------------------------------------------------------- kernel build
def job_data(job):
    """Frozen dataset arrays a job needs: plan field "data" (list of names); default = the J1.5 regression sets
    (jobs written before the registry grew). Only these .npz travel in the script (QL-A33 size limit)."""
    if "data" in job:
        return list(job["data"])
    sys.path.insert(0, ROOT)
    from bench.datasets import J15
    return list(J15)


def code_bundle(extra_files=(), data=None):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tf:
        for d in BUNDLE_DIRS:
            for f in sorted(glob.glob(os.path.join(ROOT, d, "**", "*"), recursive=True)):
                if f.endswith((".py", ".json")) and "__pycache__" not in f and "/prelim/" not in f:
                    tf.add(f, arcname=os.path.relpath(f, ROOT))
        for rel in BUNDLE_FILES:
            tf.add(os.path.join(ROOT, rel), arcname=rel)
        for f in sorted(glob.glob(os.path.join(ROOT, "assets", "data", "*.npz"))):
            if data is None or os.path.basename(f)[:-4] in data:
                tf.add(f, arcname=os.path.relpath(f, ROOT))
        for arc, path in extra_files:
            tf.add(path, arcname=arc)
    return base64.b64encode(buf.getvalue()).decode()


BOOT = r'''# ECG kernel bootstrap (generated by ops/kq.py; do not edit). job: __JID__
import os, sys, json, base64, io, tarfile, subprocess, time
print("ECG_BOOT", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), flush=True)
if __GPU__:                                   # GPU guard first: a GPU kernel without a GPU must not run on CPU
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
                           capture_output=True, text=True, timeout=60)
        ok = r.returncode == 0 and bool(r.stdout.strip())
        print("GPU:", r.stdout.strip(), flush=True)
    except Exception as e:
        ok = False
    if not ok:
        print("ECG_NO_GPU", flush=True)
        sys.exit(3)
src = "/kaggle/working/src"
os.makedirs(src, exist_ok=True)
tarfile.open(fileobj=io.BytesIO(base64.b64decode(BUNDLE)), mode="r:gz").extractall(src)
import glob as _g
for d in __ASSET_DIRS__ + sorted({os.path.dirname(p) for p in _g.glob("/kaggle/input/**/tabicl-*.whl", recursive=True)}):
    if os.path.isdir(d):                      # offline assets dataset (wheels, weights); mount path varies
        os.environ.setdefault("ECG_ASSETS", d)
print("ECG_ASSETS", os.environ.get("ECG_ASSETS"), flush=True)
wh = os.path.join(os.environ.get("ECG_ASSETS", "/nonexistent"), "wheels")
if not os.path.isdir(wh):
    wh = os.environ.get("ECG_ASSETS", "/nonexistent")   # flat layout: wheels at the dataset root
PIPS = __PIPS__
if PIPS:
    cmd = [sys.executable, "-m", "pip", "install", "-q"]
    cmd += (["--no-index", "--find-links", wh] if os.path.isdir(wh) else []) + PIPS
    r = subprocess.run(cmd, capture_output=True, text=True)
    print("pip rc", r.returncode, r.stderr[-2000:], flush=True)
    if r.returncode != 0 and os.path.isdir(wh):   # offline fallback: install every shipped wheel, no resolver
        whls = sorted(_g.glob(os.path.join(wh, "*.whl")))
        r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--no-index", "--no-deps"] + whls,
                           capture_output=True, text=True)
        print("pip no-deps rc", r.returncode, r.stderr[-2000:], flush=True)
cfg = __CFG__
cfg["out"] = "/kaggle/working/out"
prev = os.path.join(src, "prev_rows.jsonl")
if os.path.exists(prev):                      # resume a budget-partial shard: finished units are skipped
    os.makedirs(cfg["out"], exist_ok=True)
    with open(prev) as fi, open(os.path.join(cfg["out"], "rows.jsonl"), "w") as fo:
        fo.write(fi.read())
env = dict(os.environ, PYTHONPATH=src, PYTHONHASHSEED="0")
rc = subprocess.call([sys.executable, os.path.join(src, "experiments", "runner.py"), json.dumps(cfg)], env=env, cwd=src)
print("ECG_EXIT", rc, flush=True)
sys.exit(rc)
'''


def resolve_datasets(job):
    """Plan uses the placeholder "@ASSETS" (repo is public); the real ref lives in WORK/assets_ref.txt."""
    out = []
    for d in job.get("datasets", []):
        if d == "@ASSETS":
            f = os.path.join(WORK, "assets_ref.txt")
            if not os.path.exists(f):
                raise RuntimeError("@ASSETS used but WORK/assets_ref.txt is missing")
            d = open(f).read().strip()
        out.append(d)
    return out


def build(job, owner, shape, attempt_dir, prev_rows=None):
    os.makedirs(attempt_dir, exist_ok=True)
    gpu = shape in ("rtx", "t4")
    cfg = dict(job["cfg"], code_sha=git_sha())
    extra = [("prev_rows.jsonl", prev_rows)] if prev_rows and os.path.exists(prev_rows) else []
    src = BOOT.replace("__JID__", job["id"]).replace("__GPU__", repr(gpu)).replace("__CFG__", repr(cfg)) \
        .replace("__PIPS__", repr(job.get("pip", []))) \
        .replace("__ASSET_DIRS__", repr([f"/kaggle/input/{d.split('/')[-1]}" for d in resolve_datasets(job)]))
    src = "BUNDLE = " + repr(code_bundle(extra, job_data(job))) + "\n" + src
    assert len(src.encode()) < SCRIPT_LIMIT, f"kernel script {len(src.encode())} B >= {SCRIPT_LIMIT} (QL-A33)"
    with open(os.path.join(attempt_dir, "script.py"), "w") as fh:
        fh.write(src)
    meta = {"id": f"{owner}/{slug(job['id'])}", "title": slug(job["id"]), "code_file": "script.py",
            "language": "python", "kernel_type": "script", "is_private": True, "enable_gpu": gpu,
            "enable_tpu": False, "enable_internet": not gpu, "dataset_sources": resolve_datasets(job),
            "kernel_sources": [], "model_sources": [],
            "competition_sources": ["generalist-gaming-agent"] if shape == "rtx" else []}
    if gpu:   # accounts marked T4 in the secrets file (kinds column) get a T4 instead of RTX (owner, 2026-12-12)
        meta["machine_shape"] = "NvidiaRtxPro6000" if shape == "rtx" else "NvidiaTeslaT4"
    with open(os.path.join(attempt_dir, "kernel-metadata.json"), "w") as fh:
        json.dump(meta, fh, indent=1)
    return meta


def code_check(job):
    """Automatic part of the code check before any (re-)push (quy_tac_van_hanh §2)."""
    import py_compile
    for f in glob.glob(os.path.join(ROOT, "ecl", "*.py")) + glob.glob(os.path.join(ROOT, "experiments", "**", "*.py"),
                                                                       recursive=True):
        py_compile.compile(f, doraise=True)
    mod = job["cfg"]["job"].replace(".", "_")
    assert os.path.exists(os.path.join(ROOT, "experiments", "jobs", mod + ".py")), f"no job module {mod}"
    return True


# ----------------------------------------------------------------------------------------------- slots
def kind_of(job):
    return "gpu" if job.get("kind") == "gpu" else "cpu"


def active(st, alias, kind):
    ours = sum(1 for j in st.d["jobs"].values() if j.get("alias") == alias and j["status"] in ("PUSHED", "QUEUED", "RUNNING")
               and j.get("kind") == kind)
    foreign = st.acc(alias)["foreign"].get(kind, 0)
    return ours + foreign


def sync(accs, st, force=False):
    """Count active kernels per account from Kaggle, including other projects' kernels (counted, never touched)."""
    last = st.d.get("last_sync", 0)
    if not force and time.time() - last < SYNC_EVERY:
        return
    for a in accs:
        rc, out = kg(a["token"], "kernels", "list", "--mine", "--sort-by", "dateRun", "--page-size", "12", "--format", "csv")
        if rc != 0:
            ev(f"SYNC {a['alias']} list failed rc={rc}")
            continue
        foreign = {"cpu": 0, "gpu": 0}
        for line in out.splitlines()[1:]:
            ref = line.split(",")[0].strip()
            if "/" not in ref:
                continue
            if ref.split("/")[1].startswith(PREFIX):
                continue                      # ours: tracked by state
            rc2, o2 = kg(a["token"], "kernels", "status", ref)
            s = parse_status(o2)
            if s in ("RUNNING", "QUEUED"):
                rc3, o3 = kg(a["token"], "kernels", "pull", ref, "-p", os.path.join(WORK, "pull_tmp"), "-m")
                try:
                    md = json.load(open(os.path.join(WORK, "pull_tmp", "kernel-metadata.json")))
                    k = "gpu" if md.get("enable_gpu") else "cpu"
                except Exception:
                    k = "gpu"                 # unknown kind: assume the scarcer resource is taken
                foreign[k] += 1
        st.acc(a["alias"])["foreign"] = foreign
        ev(f"SYNC {a['alias']} foreign_active={foreign}")
    st.d["last_sync"] = time.time()


def rtx_ok(st, alias):
    """An account counts as RTX-capable once its J0.GPU probe is DONE (NO_GPU probes never reach DONE)."""
    ids = [f"J0.GPU-{alias}"] + (["J0.GPU-s0of1"] if alias == "e01" else [])
    return any(st.d["jobs"].get(i, {}).get("status") == "DONE" for i in ids)


def pick(accs, st, job):
    kind = kind_of(job)
    for a in accs:                            # file order = fill-first order (T7); backup accounts are last
        if job.get("acc") and a["alias"] != job["acc"]:
            continue                          # pinned (per-account probes, QR-A01)
        if job.get("rtx_verified") and not rtx_ok(st, a["alias"]):
            continue                          # only accounts whose RTX probe finished (owner, 2026-12-12)
        s = st.acc(a["alias"])
        if s["cool_until"] > time.time():
            continue
        if kind == "cpu" and s.get("cpu_bad"):
            continue
        if kind == "gpu" and s.get("gpu_cool_until", 0) > time.time():
            continue
        if st.job(job["id"]).get("avoid", {}).get(a["alias"]):
            continue
        if active(st, a["alias"], kind) < (MAXG if kind == "gpu" else MAXC):
            return a
    # every account avoided for this job -> allow them again (rule 4: return only when all are avoided)
    if st.job(job["id"]).get("avoid") and all(st.job(job["id"])["avoid"].get(a["alias"]) for a in accs):
        st.job(job["id"])["avoid"] = {}
    return None


# ----------------------------------------------------------------------------------------------- job life cycle
def deps_ok(job, st, plan_by_id):
    for dj in job.get("deps", []):
        sj = st.d["jobs"].get(dj, {})
        if sj.get("status") != "DONE":
            return False
    for g in job.get("gates", []):            # {"job": "J1.2", "spec": true}
        res = gate_result(g["job"])
        if res == "PASS":
            continue
        if res is None and job.get("spec"):
            continue                          # speculative: run now, accept later only if the gate PASSes
        return False
    return True


def gate_result(job_id):
    f = os.path.join(ROOT, "results", job_id, "status.json")
    if not os.path.exists(f):
        return None
    r = json.load(open(f)).get("result")
    if r in ("PASS", "SUPPORT", "INFO"):
        return "PASS"
    # a pre-registered fail_action may still let dependants run (decision logged in state/DECISIONS.md)
    gd = os.path.join(ROOT, "state", "gate_decisions.json")
    dec = json.load(open(gd)).get(job_id, {}) if os.path.exists(gd) else {}
    if dec.get("proceed") or dec.get("run_dependants"):   # run_dependants: fail_action keeps dependants (D-013)
        return "PASS"
    return r


def push(job, accs, st):
    sj = st.job(job["id"])
    a = pick(accs, st, job)
    if a is None:
        return False
    try:
        code_check(job)
    except Exception as e:
        sj.update(status="NEEDS_FIX", reason=f"code_check: {e}")
        ev(f"NEEDS_FIX {job['id']} code_check {e}")
        return False
    shape = ("t4" if "T4" in a.get("kinds", "") else "rtx") if kind_of(job) == "gpu" else "cpu"
    n = len(sj["attempts"]) + 1
    adir = os.path.join(WORK, "attempts", job["id"], f"a{n:02d}")
    prev = sj.get("prev_rows")
    meta = build(job, a["user"], shape, adir, prev)
    rc, out = kg(a["token"], "kernels", "push", "-p", adir, timeout=600)
    if "successfully pushed" not in out.lower():
        msg = out.strip()[-300:]
        ev(f"PUSHFAIL {job['id']} {a['alias']} rc={rc} {anon_text(msg, accs)}")
        if "Maximum" in out and "session" in out:
            st.acc(a["alias"])["cool_until"] = time.time() + 300
            st.d["last_sync"] = 0             # re-sync slot counts (QL-A59)
        elif "accept" in out.lower() and "rules" in out.lower():
            sj.setdefault("avoid", {})[a["alias"]] = True
        return False
    sj.update(status="PUSHED", alias=a["alias"], owner=a["user"], kind=kind_of(job), slug=slug(job["id"]),
              pushed_at=time.time(), shape=shape, code_sha=git_sha())
    sj["attempts"].append(dict(n=n, alias=a["alias"], shape=shape, pushed_at=time.time(), dir=adir))
    ev(f"PUSH {job['id']} -> {a['alias']} ({shape}) attempt {n}")
    return True


def cancel_queued(job, a, st, why):
    sj = st.job(job["id"])
    rc, out = kg(a["token"], "kernels", "status", f"{a['user']}/{sj['slug']}")
    if parse_status(out) != "QUEUED":         # only when SURELY queued (QL-B10)
        return False
    kg(a["token"], "kernels", "delete", "-y", f"{a['user']}/{sj['slug']}")
    fails = st.acc(a["alias"])["fails"]
    fails[job["id"]] = fails.get(job["id"], 0) + 1
    if sj.get("kind") == "cpu":
        st.acc(a["alias"])["cpu_bad"] = True  # QR-A01
    if fails[job["id"]] >= MAX_TRIES_PER_ACC or sj.get("kind") == "cpu":
        sj.setdefault("avoid", {})[a["alias"]] = True
        ev(f"MOVE-ACC {job['id']} avoid {a['alias']}")
    sj["status"] = "TODO"
    ev(f"CANCEL {job['id']} on {a['alias']}: {why}")
    return True


def drop(job, accs, st):
    """Job no longer needed (e.g. covered by a local run): delete only if SURELY queued; a running kernel is
    left to finish (its slot frees itself) and is simply not merged."""
    sj = st.job(job["id"])
    a = next(x for x in accs if x["alias"] == sj["alias"])
    rc, out = kg(a["token"], "kernels", "status", f"{a['user']}/{sj['slug']}")
    s = parse_status(out)
    if s == "QUEUED":
        kg(a["token"], "kernels", "delete", "-y", f"{a['user']}/{sj['slug']}")
        sj["status"] = "DROPPED"
        ev(f"DROP {job['id']} on {a['alias']}: deleted while QUEUED")
    elif s in ("COMPLETE", "ERROR", "CANCEL_ACKNOWLEDGED", "CANCELLED"):
        sj["status"] = "DROPPED"
        ev(f"DROP {job['id']} on {a['alias']}: already {s}")


def poll(job, accs, st):
    sj = st.job(job["id"])
    a = next(x for x in accs if x["alias"] == sj["alias"])
    rc, out = kg(a["token"], "kernels", "status", f"{a['user']}/{sj['slug']}")
    s = parse_status(out)
    now = time.time()
    if s == "UNKNOWN":
        sj["unknown"] = sj.get("unknown", 0) + 1
        return
    if s == "QUEUED":
        sj["status"] = "QUEUED"
        if now - sj["pushed_at"] > Q_TIMEOUT[sj["shape"]]:
            cancel_queued(job, a, st, f"QUEUED > {Q_TIMEOUT[sj['shape']] // 60} min")
    elif s == "RUNNING":
        if sj["status"] != "RUNNING":
            sj["started_at"] = now
            sj["attempts"][-1]["queue_s"] = round(now - sj["pushed_at"])
            ev(f"RUNNING {job['id']} on {a['alias']} (queued {now - sj['pushed_at']:.0f}s)")
        sj["status"] = "RUNNING"
    elif s in ("COMPLETE", "ERROR", "CANCEL_ACKNOWLEDGED", "CANCELLED"):
        download(job, a, st, s)


def download(job, a, st, kstate):
    sj = st.job(job["id"])
    att = sj["attempts"][-1]
    dest = os.path.join(WORK, "attempts", job["id"], f"a{att['n']:02d}", "output")
    os.makedirs(dest, exist_ok=True)
    rc, out = kg(a["token"], "kernels", "output", f"{a['user']}/{sj['slug']}", "-p", dest, "-o", timeout=1800)
    log = ""
    for f in glob.glob(os.path.join(dest, "**", "*.log"), recursive=True) + glob.glob(os.path.join(dest, "*.log")):
        log += open(f, errors="ignore").read()
    for f in glob.glob(os.path.join(dest, "**", "*"), recursive=True):   # anonymize everything we keep
        if os.path.isfile(f) and f.endswith((".log", ".json", ".jsonl", ".txt", ".csv")) and os.path.getsize(f) < 200e6:
            t = open(f, errors="ignore").read()
            if a["user"] in t:
                open(f, "w").write(t.replace(a["user"], a["alias"]))
    meta_f = glob.glob(os.path.join(dest, "**", "out", "meta.json"), recursive=True) + \
        glob.glob(os.path.join(dest, "out", "meta.json"))
    rows_f = [f.replace("meta.json", "rows.jsonl") for f in meta_f]
    now = time.time()
    att.update(kaggle_state=kstate, finished_at=now, run_s=round(now - sj.get("started_at", now)))
    if meta_f and os.path.exists(rows_f[0]):
        meta = json.load(open(meta_f[0]))
        res_dir = os.path.join(ROOT, "results", "raw", job["cfg"]["job"], job["id"])
        os.makedirs(res_dir, exist_ok=True)
        for name in ("rows.jsonl", "meta.json", "errors.jsonl"):
            p = os.path.join(os.path.dirname(meta_f[0]), name)
            if os.path.exists(p):
                with open(p) as fi, open(os.path.join(res_dir, name), "w") as fo:
                    fo.write(fi.read())
        if meta.get("failed"):
            sj["status"] = "NEEDS_FIX"
            sj["reason"] = "unit errors (ECG_JOB_FAILED): see errors.jsonl"
        elif meta.get("remaining"):
            sj["status"] = "TODO"             # budget-partial: re-push resumes from these rows
            sj["prev_rows"] = os.path.join(res_dir, "rows.jsonl")
        else:
            sj["status"] = "DONE"
    elif "ECG_NO_GPU" in log:                 # QL-A51: a property of the (account, RTX) pair, not of the attempt
        sj["status"] = "TODO"
        acc = st.acc(a["alias"])
        acc["nogpu"] = acc.get("nogpu", 0) + 1
        if acc["nogpu"] >= 2:
            acc["gpu_cool_until"] = time.time() + 2 * 3600
            acc["nogpu"] = 0
            ev(f"TIER-COOL {a['alias']} rtx 2h (NO_GPU x2; check competition rules / pull -m image, QL-A51)")
    elif "Traceback" in log or "ECG_JOB_FAILED" in log or ("ECG_EXIT" in log and "ECG_EXIT 0" not in log):
        sj["status"] = "NEEDS_FIX"
        sj["reason"] = "CODE: traceback in log"
    elif "MemoryError" in log or "Killed" in log:
        sj["status"] = "NEEDS_FIX"
        sj["reason"] = "OOM"
    else:
        sj["status"] = "TODO"                 # INFRA: no output -> re-push (QR-A02: check proxy first)
        sj["infra"] = sj.get("infra", 0) + 1
    if sj.get("infra", 0) >= 3 and sj["status"] == "TODO":
        sj["status"] = "NEEDS_FIX"
        sj["reason"] = "3 INFRA failures: inspect manually"
    st.d["ledger"].append(dict(job=job["id"], alias=a["alias"], shape=sj["shape"], kaggle=kstate,
                               result=sj["status"], queue_s=att.get("queue_s"), run_s=att.get("run_s"), t=now))
    ev(f"{sj['status']} {job['id']} ({kstate}) on {a['alias']} run={att.get('run_s')}s")


def merge_ready(plan, st):
    """When every shard of a registry job is DONE, merge + reduce -> results/<job>/status.json (gate)."""
    by_job = {}
    for j in plan:
        by_job.setdefault(j["cfg"]["job"], []).append(j)
    for jid, shards in by_job.items():
        if any(s.get("nomerge") for s in shards):
            continue
        live = [s for s in shards if not s.get("drop")]          # dropped shards never block a merge
        if live and all(st.job(s["id"])["status"] == "DONE" for s in live):
            sf = os.path.join(ROOT, "results", jid, "status.json")
            if not os.path.exists(sf):
                r = subprocess.run([sys.executable, os.path.join(ROOT, "ops", "merge.py"), jid], capture_output=True,
                                   text=True, cwd=ROOT)
                ev(f"MERGE {jid} rc={r.returncode} {r.stdout.strip()[-200:]} {r.stderr.strip()[-300:]}")


def cycle(plan, accs, st):
    byid = {j["id"]: j for j in plan}
    sync(accs, st)
    for jid, sj in list(st.d["jobs"].items()):
        if sj["status"] in ("PUSHED", "QUEUED", "RUNNING") and jid in byid:
            if byid[jid].get("drop"):
                drop(byid[jid], accs, st)
            else:
                poll(byid[jid], accs, st)
        elif sj["status"] == "TODO" and jid in byid and byid[jid].get("drop"):
            sj["status"] = "DROPPED"
            ev(f"DROP {jid} (not started)")
    merge_ready(plan, st)
    for j in sorted(plan, key=lambda j: (j.get("prio", 5), -j.get("est_h", 0))):   # critical path, then LPT
        if st.job(j["id"])["status"] == "TODO" and not j.get("hold") and deps_ok(j, st, byid):
            push(j, accs, st)
    st.save(accs)


def main():
    cmd = sys.argv[1]
    accs = accounts()
    os.makedirs(WORK, exist_ok=True)
    lockf = open(os.path.join(WORK, "kq.lock"), "w")
    if cmd in ("loop", "once"):
        try:
            fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)   # single orchestrator (QL-A57 restart races)
        except OSError:
            sys.exit("another kq instance holds the lock")
    st = State()
    plan = []
    for p in (sys.argv[2:] if cmd in ("loop", "once") else []):
        plan += json.load(open(p))
    if cmd == "status":
        for jid, sj in sorted(st.d["jobs"].items()):
            print(f"{jid:28s} {sj['status']:10s} {sj.get('alias', '-'):4s} tries={len(sj['attempts'])} {sj.get('reason', '')}")
    elif cmd == "pullmeta":                   # server-side metadata of our kernel (docker image: private-byod?)
        sj = st.job(sys.argv[2])
        a = next(x for x in accs if x["alias"] == sj["alias"])
        d = os.path.join(WORK, "pull_meta")
        rc, out = kg(a["token"], "kernels", "pull", f"{a['user']}/{sj['slug']}", "-p", d, "-m")
        md = json.load(open(os.path.join(d, "kernel-metadata.json")))
        print(json.dumps({k: md.get(k) for k in ("docker_image", "machine_shape", "keywords", "enable_gpu",
                                                  "competition_sources", "enable_internet")}))
    elif cmd == "sync":
        sync(accs, st, force=True)
        st.save(accs)
    elif cmd == "once":
        cycle(plan, accs, st)
    elif cmd == "loop":
        ev(f"LOOP start jobs={len(plan)} accounts={len(accs)} code_sha={git_sha()}")
        st.d["last_sync"] = 0
        mtimes = {p: os.path.getmtime(p) for p in sys.argv[2:]}
        while True:
            if any(os.path.getmtime(p) != t for p, t in mtimes.items()):   # plan edited: reload, no restart
                try:
                    plan = [j for p in sys.argv[2:] for j in json.load(open(p))]
                    mtimes = {p: os.path.getmtime(p) for p in sys.argv[2:]}
                    ev(f"PLAN reloaded jobs={len(plan)}")
                except (OSError, ValueError) as e:
                    ev(f"PLAN reload failed ({e}); keeping the previous plan")
            try:
                cycle(plan, accs, st)
            except Exception as e:            # never die silently; state is saved every cycle
                ev(f"CYCLE_ERROR {type(e).__name__}: {anon_text(str(e), accs)[:300]}")
                st.save(accs)
            if os.path.exists(os.path.join(WORK, "stop")):   # graceful restart point (state saved)
                os.remove(os.path.join(WORK, "stop"))
                ev("LOOP stop requested; exiting between cycles")
                break
            final = all(st.job(j["id"])["status"] in ("DONE", "NEEDS_FIX", "DROPPED") for j in plan
                        if not j.get("hold"))
            if final:
                ev("LOOP all jobs final")
                break
            time.sleep(30)


if __name__ == "__main__":
    main()

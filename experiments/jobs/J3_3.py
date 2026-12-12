"""J3.3 — reproduction package (registry: "re-run the main tables from clean; fixed seeds; 2 machines").
Protocol fixed before any rerun row (D-016):
  Part A (this job, Kaggle RTX e03 = a different machine from the originals: local container / Kaggle CPU e02):
    a fixed random sample (seed 3303) of the ORIGINAL units of the gate jobs, re-run from a clean code bundle:
      J1.1 (G0), J1.2 (G1a), J1.3 (G1b), J1.5 (G1c), J2.0 (G1d), J2.6 (H18), J3.1/J3.5 (G3): 8 units each;
      J2.1 (G2) and J3.2 (G3): 8 units per arm (TFM arm on cuda, kernel arm on CPU).
    Each re-run row is matched to its original row by (uid, method/arm keys) and every numeric field is compared
    except time/memory/provenance fields. Reproduced iff all compared fields agree within
      rel tol 1e-6 (CPU-only rows) or 1e-3 (rows whose method uses a TFM on GPU), and integer fields exactly.
  Part B (local, ops/repro_tables.py): a clean clone at HEAD regenerates every results/<job>/status.json from the
    committed raw rows; reproduced iff the gate "result" (and counts) are identical.
  Version check (per job, local): the original rows' code_sha must be a clean commit (no "-dirty"/"-wip") whose
    ecl/, bench/ and experiments/jobs/common.py have no MODIFIED file vs HEAD (added files ignored); otherwise the job is a VERSION GAP: its sampled
    units are still re-run at HEAD and the agreement is reported, but it cannot count as reproduced.
  PASS iff 100% of A and B reproduce and there is no version gap (registry criterion "tái lập 100%").
Original configs per row family (no cfg was stored in meta.json): J2.1/J3.2 rows carry "-k" in uid for the kernel arm.
"""
import json
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SEED = 3303
PER = 8
JOBS = ("J1.1", "J1.2", "J1.3", "J1.5", "J2.0", "J2.6", "J3.1", "J3.5", "J2.1", "J3.2")
SKIP = {"fit_time", "unit_wall_s", "fit_s", "wall_s", "rss_gb", "t", "code_sha", "gpu", "job", "data_file",
        "subprocess_wall_s", "tfm_forwards", "tfm_label_columns", "defaults_hash", "time_s", "cost_ratio",
        "t_egc", "t_tfm", "egc_s", "tfm_s", "fit_time_s"}


def _orig_rows(job):
    base = os.path.join(ROOT, "results", "raw", job)
    rows = []
    for d in sorted(os.listdir(base)) if os.path.isdir(base) else []:
        f = os.path.join(base, d, "rows.jsonl")
        if os.path.exists(f):
            rows += [dict(json.loads(x), _src=d) for x in open(f) if x.strip()]
    return rows


def _cfgs(job):
    if job == "J2.1":
        return [dict(list="dev", device="cuda"), dict(list="dev", arm="kernel", device="cpu")]
    if job == "J3.2":
        return [dict(list="holdout", device="cuda"), dict(list="holdout", arm="kernel", device="cpu")]
    if job == "J2.0":
        return [dict(device="cuda")]
    return [{}]


UNITS_FILE = os.path.join(ROOT, "experiments", "jobs", "J3_3_units.json")   # frozen sample (bundled to Kaggle)


def units(cfg):
    if os.path.exists(UNITS_FILE) and not cfg.get("resample"):
        return json.load(open(UNITS_FILE))
    from experiments.runner import job_module
    out = []
    rng = np.random.default_rng(SEED)
    for job in JOBS:
        have = {r.get("uid") for r in _orig_rows(job)}
        mod = job_module(job)
        for c in _cfgs(job):
            us = [u for u in mod.units(c) if u.get("uid") in have]
            if job == "J2.0":
                us = [u for u in us if "tabpfn" not in json.dumps(u)]
            pick = sorted(rng.choice(len(us), min(PER, len(us)), replace=False).tolist()) if us else []
            for i in pick:
                u = dict(us[i])
                out.append(dict(uid=f"{job}|{u['uid']}", job=job, orig=u, est_s=float(u.get("est_s", 60))))
    return out


def run(u):
    from experiments.runner import job_module
    rows = job_module(u["job"]).run(dict(u["orig"]))
    rows = rows if isinstance(rows, list) else [rows]
    return [dict(r, uid=u["orig"]["uid"], rjob=u["job"]) for r in rows]


def _key(r):
    return tuple((k, r.get(k)) for k in ("uid", "method", "arm", "memory", "dataset", "regime", "split",
                                          "variant", "cell", "scenario", "seed", "n") if k in r)


def _cmp(a, b, tol):
    bad = []
    for k, va in a.items():
        if k in SKIP or k.startswith("_") or k.endswith("_s") or k not in b:
            continue
        vb = b[k]
        if isinstance(va, bool) or isinstance(vb, bool) or isinstance(va, int) and isinstance(vb, int):
            if va != vb:
                bad.append((k, va, vb))
        elif isinstance(va, float) and isinstance(vb, (int, float)):
            if not np.isclose(va, vb, rtol=tol, atol=tol * 1e-3, equal_nan=True):
                bad.append((k, va, vb))
        elif isinstance(va, list) and va != vb and not (
                len(va) == len(vb) and all(isinstance(x, (int, float)) for x in va + vb)
                and np.allclose(va, vb, rtol=tol, atol=tol * 1e-3)):
            bad.append((k, str(va)[:60], str(vb)[:60]))
    return bad


def _version(job):
    import subprocess
    shas = sorted({str(r.get("code_sha")) for r in _orig_rows(job)})
    out = {}
    for sh in shas:
        if sh.endswith(("-dirty", "-wip")) or sh == "None":
            out[sh] = "uncommitted code"
            continue
        rc = subprocess.run(["git", "-C", ROOT, "diff", "--quiet", "--diff-filter=M", sh, "HEAD", "--", "ecl", "bench",
                             "experiments/jobs/common.py"], capture_output=True).returncode
        out[sh] = "same" if rc == 0 else ("code changed" if rc == 1 else "unknown sha")
    return out


def reduce(rows, cfg):
    per_job, fails = {}, []
    orig = {}
    for job in JOBS:
        for r in _orig_rows(job):
            orig.setdefault((job, _key(r)), r)
    for r in rows:
        job = r.get("rjob")
        o = orig.get((job, _key(r)))
        st = per_job.setdefault(job, dict(compared=0, reproduced=0, unmatched=0))
        st.setdefault("version", _version(job))
        if o is None:
            st["unmatched"] += 1
            fails.append(dict(job=job, uid=r.get("uid"), why="no original row with the same key"))
            continue
        tol = 1e-3 if "TFM" in str(r.get("method", "")) or r.get("memory") or job == "J2.0" else 1e-6
        bad = _cmp(r, o, tol)
        st["compared"] += 1
        gap = any(v != "same" for v in st["version"].values())
        if bad and not gap:
            fails.append(dict(job=job, uid=r.get("uid"), key=str(_key(r))[:120], diffs=bad[:5]))
        if not bad:
            st["reproduced"] += 1
    tb = os.path.join(ROOT, "results", "J3.3", "tables.json")
    tables = json.load(open(tb)) if os.path.exists(tb) else None
    gaps = sorted(j for j, st in per_job.items() if any(v != "same" for v in st.get("version", {}).values()))
    a_ok = bool(rows) and not fails and not gaps
    b_ok = bool(tables) and tables.get("all_identical") is True
    return dict(gate="G3", result="PASS" if a_ok and b_ok else ("INCOMPLETE" if tables is None else "FAIL"),
                part_a=dict(ok=a_ok, per_job=per_job, failures=fails[:60], version_gaps=gaps),
                part_b=dict(ok=b_ok, tables=tables),
                rule="PASS iff 100% of re-run rows match originals (rel 1e-6 CPU / 1e-3 GPU-TFM rows) and every "
                     "status.json regenerates identically from a clean clone (D-016)")

"""G0-A — code integrity and reproducibility (runbook §2, tests G0-A-01..07).

Run: python research_v1/jobs/G0-A/run_g0a.py   (from repo root, venv active)
Writes research_v1/jobs/G0-A/{checks.json,test_report.md,raw/} and research_v1/environment.lock.
G0-A-06 needs the real TFM stack (torch + tabicl + checkpoint) and is reported BLOCKED when absent:
a mock-only test does not satisfy it (runbook G0-A-06).
"""
from __future__ import annotations

import json, subprocess, sys, time, traceback, warnings
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from research_v1.lib import prov  # noqa: E402

OUT = Path(__file__).resolve().parent
RAW = OUT / "raw"; RAW.mkdir(exist_ok=True)
checks = {}


def rec(tid, status, detail):
    checks[tid] = dict(status=status, detail=detail)
    print(f"{tid}: {status} — {detail if isinstance(detail, str) else json.dumps(detail, default=str)[:200]}")


# ---------- G0-A-01 environment lock
freeze = subprocess.check_output([sys.executable, "-m", "pip", "freeze", "--all"], text=True)
lock = prov.RV1 / "environment.lock"
env = prov.environment()
lock.write_text("# research_v1 environment lock (pip freeze --all)\n# " + json.dumps(env, sort_keys=True) + "\n" + freeze)
rec("G0-A-01", "PASS", dict(lock=str(lock.relative_to(ROOT)), lock_sha256=prov.sha256_file(lock), env=env))

# ---------- G0-A-02 full unit suite (all tests, not a subset)
t = time.time()
p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rA", "tests"], cwd=ROOT, capture_output=True, text=True)
(RAW / "pytest_full.log").write_text(p.stdout + p.stderr)
tail = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ""
rec("G0-A-02", "PASS" if p.returncode == 0 else "FAIL", dict(summary=tail, seconds=round(time.time() - t, 1),
    note="TFM tests (test_egc_tfm*.py) use FakeTFM mocks; they do not cover G0-A-06"))

# ---------- G0-A-03 reference equivalence (optimized ecl vs ecl/_reference) on fixed synthetic inputs
import ecl.egc as E, ecl._reference.egc as R  # noqa: E402
tol = 0.0  # predeclared: bitwise (the repository contract, CLAUDE.md "tương đương bit")
eq = []
for kind in ("additive", "pair"):
    for n, seed in ((300, 0), (800, 1), (1500, 2)):
        rng = np.random.default_rng(1000 + seed)
        X = rng.normal(size=(n, 6))
        y = np.sin(2 * X[:, 0]) + (X[:, 1] * X[:, 2] if kind == "pair" else 0.5 * X[:, 3] ** 2) + 0.3 * rng.normal(size=n)
        Xq = rng.normal(size=(200, 6))
        a = E.EGC(random_state=seed).fit(X, y); b = R.EGC(random_state=seed).fit(X, y)
        pa, pb = a.predict(Xq), b.predict(Xq)
        a.refit(X, y); b.refit(X, y)
        ra, rb = a.predict(Xq, refit=True), b.predict(Xq, refit=True)
        d = float(max(np.max(np.abs(pa - pb)), np.max(np.abs(ra - rb))))
        eq.append(dict(kind=kind, n=n, seed=seed, max_abs_diff=d, steps=len(getattr(a, "path_", []) or [])))
ok = all(e["max_abs_diff"] <= tol for e in eq)
rec("G0-A-03", "PASS" if ok else "FAIL", dict(tolerance=tol, cases=eq))

# ---------- G0-A-04 determinism: same fixed-seed job twice in fresh processes
job = r"""
import sys, json, numpy as np; sys.path.insert(0, %r)
from ecl.egc import EGC
rng = np.random.default_rng(7); X = rng.normal(size=(1000, 8)); y = np.sin(X[:,0]) + X[:,1]*X[:,2] + 0.3*rng.normal(size=1000)
idx = rng.permutation(1000); tr, te = idx[:800], idx[800:]
m = EGC(random_state=3).fit(X[tr], y[tr]); p = m.predict(X[te]); m.refit(X[tr], y[tr]); q = m.predict(X[te], refit=True)
print(json.dumps(dict(split=int(np.sum(tr * np.arange(800))), p=p.tolist(), q=q.tolist())))
""" % str(ROOT)
outs = [json.loads(subprocess.check_output([sys.executable, "-c", job], text=True)) for _ in range(2)]
d = max(float(np.max(np.abs(np.array(outs[0][k]) - np.array(outs[1][k])))) for k in ("p", "q"))
rec("G0-A-04", "PASS" if outs[0]["split"] == outs[1]["split"] and d == 0.0 else "FAIL",
    dict(same_split=outs[0]["split"] == outs[1]["split"], max_abs_diff=d, tolerance=0.0))

# ---------- G0-A-05 numerical edge cases
from ecl.egc_clf import EGCClassifier  # noqa: E402
rng = np.random.default_rng(11)


def base(n=400, d=5):
    X = rng.normal(size=(n, d)); return X, np.sin(X[:, 0]) + 0.3 * rng.normal(size=n)


cases = {}
X, y = base(); X[:, 2] = 3.0; cases["constant_column"] = ("reg", X, y)
X, y = base(); X[200:] = X[:200]; y[200:] = y[:200]; cases["duplicate_rows"] = ("reg", X, y)
X, y = base(); X[:, 3] = np.nan; cases["all_missing_column"] = ("reg", X, y)
X, y = base(); cases["one_class_labels"] = ("clf", X, np.zeros(len(y), int))
X, y = base(n=60, d=200); cases["n_lt_d"] = ("reg", X, y)
X, y = base(n=40, d=80); cases["d_gt_n_small"] = ("reg", X, y)
X, y = base(); X[:, 1] = X[:, 0] + 1e-9 * rng.normal(size=len(X)); cases["near_singular_kernel"] = ("reg", X, y)
X, y = base(); X[:, 0] *= 1e8; X[:, 1] *= 1e-8; cases["extreme_feature_scales"] = ("reg", X, y)
X, y = base(); cases["extreme_target_scale"] = ("reg", X, y * 1e7)
X, y = base(); cases["binary_rare_1pct"] = ("clf", X, (rng.random(len(y)) < 0.01).astype(int))
ec = {}
for name, (task, X, y) in cases.items():
    Xq = X[:50].copy()
    try:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            if task == "reg":
                m = E.EGC(random_state=0).fit(X, y)
                out = np.asarray(m.predict(Xq)); bad = int(np.sum(~np.isfinite(out)))
                verdict = "OK" if bad == 0 else "SILENT_NAN"
            else:
                m = EGCClassifier(random_state=0).fit(X, y)
                P = np.asarray(m.predict_proba(Xq))
                bad = int(np.sum(~np.isfinite(P)) + np.sum((P < 0) | (P > 1)))
                verdict = "OK" if bad == 0 else "INVALID_PROBA"
        ec[name] = dict(verdict=verdict, n_bad=bad, warnings=sorted({str(x.category.__name__) for x in w}))
    except Exception as e:  # an explicit, informative error is acceptable; a silent NaN is not
        msg = f"{type(e).__name__}: {str(e)[:200]}"
        ec[name] = dict(verdict="CONTRACT_ERROR" if "EGCClassifier:" in str(e) or "EGC:" in str(e) else "UNHANDLED",
                        error=msg)
silent = [k for k, v in ec.items() if v["verdict"] in ("SILENT_NAN", "INVALID_PROBA")]
unhandled = [k for k, v in ec.items() if v["verdict"] == "UNHANDLED"]
contract = [k for k, v in ec.items() if v["verdict"] == "CONTRACT_ERROR"]
rec("G0-A-05", "PASS" if not silent and not unhandled else "FAIL",
    dict(cases=ec, silent_failures=silent, unhandled_crashes=unhandled, documented_contract_errors=contract,
         rule="silent NaN/invalid probability or unhandled library exception = FAIL; an explicit input-contract "
              "error raised by ecl with the reason = handled"))

# ---------- G0-A-06 real TFM integration (no mock)
try:
    import torch, tabicl  # noqa: F401
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rA", "tests/test_memory_tfm.py"], cwd=ROOT,
                       capture_output=True, text=True)
    (RAW / "pytest_memory_tfm.log").write_text(p.stdout + p.stderr)
    tail = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ""
    ran = "skipped" not in tail and "passed" in tail
    rec("G0-A-06", "PASS" if p.returncode == 0 and ran else ("BLOCKED" if not ran else "FAIL"),
        dict(summary=tail, backend="tabicl v2 (tabicl-regressor-v2-20260212.ckpt), CPU", tolerance=1e-5,
             torch=torch.__version__, note="real checkpoint, no mock; GPU re-check (1e-3 rel) pending on Kaggle"))
except Exception as e:
    rec("G0-A-06", "BLOCKED", f"real TFM stack unavailable here ({type(e).__name__}: {e}); "
        "pytorch/huggingface/kaggle hosts not reachable from this container — must run on Kaggle GPU")

# ---------- G0-A-07 provenance: rows without full provenance are refused
r = prov.base_row("G0-A", "G0", "G0-A-07", "NA", model_name="EGC", license_id="repo", dataset_id="synthetic",
                  dataset_hash=prov.sha256_array(np.zeros(3)), split_hash="na", grouping_rule="none", seed=0,
                  primary_metric="none", primary_value=0.0, runtime_fit_s=0.0, runtime_predict_s=0.0,
                  peak_ram_mb=prov.peak_ram_mb(), artifact_uri="research_v1/jobs/G0-A")
tmp = RAW / "prov_probe.jsonl"; tmp.unlink(missing_ok=True)
prov.write_rows(tmp, [r]); accepted = True
bad = dict(r); bad["dataset_hash"] = None
try:
    prov.write_rows(tmp, [bad]); refused = False
except ValueError:
    refused = True
schema_ok = set(prov.REQUIRED) <= set(r)
rec("G0-A-07", "PASS" if accepted and refused and schema_ok else "FAIL",
    dict(complete_row_accepted=accepted, incomplete_row_refused=refused, n_required=len(prov.REQUIRED),
         tree_dirty=prov.tree_dirty()))

(OUT / "checks.json").write_text(json.dumps(dict(commit=prov.commit_sha(), code_hash=prov.code_hash(), checks=checks),
                                            indent=1, default=str))

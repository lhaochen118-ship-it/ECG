"""W0 — C0-01..C0-06 repository / protocol / split / seed / data / novelty audits."""
from __future__ import annotations

import json
import subprocess

import numpy as np

from research_v6.common.core import ROOT, hash_array, make_rng

AUDITED_HEAD = "0b3b08f9497a10b89a0f741b75faa31c5f042dcc"
PROTECTED = ["ecl", "ops/kq.py", "research_v5/common", "research_v5/track_e", "research_v5/track_p",
             "research_v5/track_s", "research_v5/results", "research_v5/protocol"]
SIZES = {"C0-03": {"smoke": 1, "screening": 100, "full": 100}, "C0-04": {"smoke": 3, "screening": 100, "full": 100}}


def _git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def units(level):
    out = [dict(test_id=t, unit_id=0, level=level) for t in ("C0-01", "C0-02", "C0-05", "C0-06")]
    out += [dict(test_id="C0-03", unit_id=k, level=level, start=k * 10, count=min(10, SIZES["C0-03"][level] - k * 10),
                 cost=1) for k in range((SIZES["C0-03"][level] + 9) // 10)]
    if level == "full":
        out += [dict(test_id="C0-03", unit_id=f"real|{t}", level=level, real=t, cost=2)
                for t in ("bike_sharing_dc", "wind_ireland", "moneyball", "diamonds", "house_prices_ames",
                          "employee_salaries", "qsar_tid_11", "california_housing")]
    n4 = SIZES["C0-04"][level]
    out += [dict(test_id="C0-04", unit_id=k, level=level, start=k * 5, count=min(5, n4 - k * 5), cost=5)
            for k in range((n4 + 4) // 5)]
    return out


def c01(u):
    head = _git("rev-parse", "HEAD")
    diff = _git("diff", "--stat", AUDITED_HEAD, "--", *PROTECTED)
    dirty = _git("status", "--porcelain", "--", *PROTECTED)
    return dict(head=head, audited_head=AUDITED_HEAD, protected_diff=diff, protected_dirty=dirty,
                n_checks=1, n_fail=int(bool(diff) or bool(dirty)))


def c02(u):
    import shutil
    from research_v6.common.lock import lock, verify
    d = ROOT / "research_v6" / "results" / "W0-AUDIT" / "toy_job"
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    (d / "protocol.md").write_text("toy protocol\n")
    (d / "analysis.py").write_text("# toy analysis\n")
    checks = []
    lock(d, "w0_audit")
    checks.append(verify(d)[0] is True)
    (d / "protocol.md").write_text("toy protocol EDITED\n")
    checks.append(verify(d)[0] is False)
    (d / "protocol.md").write_text("toy protocol\n")
    checks.append(verify(d)[0] is True)
    (d / "raw" / "full").mkdir(parents=True)
    (d / "raw" / "full" / "x.jsonl").write_text("{}\n")
    try:
        lock(d, "w0_audit")
        checks.append(False)
    except RuntimeError:
        checks.append(True)
    shutil.rmtree(d)
    return dict(n_checks=len(checks), n_fail=int(sum(not c for c in checks)))


def c03(u):
    from research_v6.experiments.w3_development import make_split
    fails, n = 0, 0
    if "real" in u:
        from research_v5.experiments.e3_real import load_task, to_numeric
        X, y, meta = load_task(u["real"])
        des = ["E3", "E3b"] if meta.get("time") is not None and u["real"] in ("bike_sharing_dc", "wind_ireland") \
            else ["IID"]
        for dz in des:
            for s in range(3):
                sp = make_split(u["real"], dz, make_rng("C0-03", s, f"{u['real']}|{dz}"), None, y, meta)
                fails += int(not _iso(sp, meta, dz))
                n += 1
        return dict(n_checks=n, n_fail=fails, task=u["real"])
    for r in range(u["start"], u["start"] + u["count"]):
        rng = make_rng("C0-03", r)
        m = 100 if u["level"] == "smoke" else int(rng.integers(100, 5000))
        g = rng.integers(0, max(2, m // 10), m) if r % 2 else None
        meta = dict(groups=g, time=None)
        sp = make_split("synthetic", "IID", rng, None, np.zeros(m), meta)
        fails += int(not _iso(sp, meta, "IID"))
        n += 1
    return dict(n_checks=n, n_fail=fails)


def _iso(sp, meta, des):
    parts = [sp[k] for k in ("H", "S", "V", "M", "TE")]
    allidx = np.concatenate(parts)
    ok = len(allidx) == len(np.unique(allidx))
    g = meta.get("groups")
    if g is not None:
        sets = [set(np.asarray(g)[p].tolist()) for p in parts]
        ok = ok and all(not (sets[i] & sets[j]) for i in range(5) for j in range(i + 1, 5))
    t = meta.get("time")
    if des in ("E3", "E3b") and t is not None:
        t = np.asarray(t)
        ok = ok and t[sp["H"]].max() < t[sp["S"]].min() and t[sp["S"]].max() < t[np.r_[sp["V"], sp["M"], sp["TE"]]].min()
        if des == "E3":
            ok = ok and t[sp["V"]].max() < t[np.r_[sp["M"], sp["TE"]]].min()
    return bool(ok)


def c04(u):
    from research_v6.experiments.w1_correctness import _pipe_once
    fails = 0
    for r in range(u["start"], u["start"] + u["count"]):
        hs = []
        for _ in range(2):
            P, X, y, idx, F = _pipe_once(1000 + r)
            plan = P.build(F, X[idx["S"]], X[idx["S"]], y[idx["S"]], seed=r)
            cert = P.certify_plan(plan, X[idx["V"]], y[idx["V"]], X[idx["M"]], 0.25)
            hs.append((hash_array(y), plan["plan_hash"], hash_array(P.predict(plan, cert, X)), cert["state"]))
        fails += int(hs[0] != hs[1])
    return dict(n_checks=u["count"], n_fail=fails)


def c05(u):
    led = json.loads((ROOT / "research_v5" / "DATA_USAGE_LEDGER.json").read_text())
    used = {t[0]: t[3] for t in led["tasks"]}
    dev = ["moneyball", "bike_sharing_dc", "diamonds", "wind_ireland", "house_prices_ames", "employee_salaries",
           "qsar_tid_11", "california_housing"]
    fresh = ["mercedes_benz", "allstate_claims", "superconductivity", "physiochemical_protein", "grid_stability",
             "cpu_activity"]
    dev_ok = {t: any("research_v5" in j for j in used.get(t, [])) for t in dev}
    fresh_status = {t: used.get(t, []) for t in fresh}
    v4 = (ROOT / "research_v4" / "jobs" / "V4-R0-DATA" / "DATA_V4.md").read_text()
    lic = {t: next((l for l in v4.splitlines() if l.startswith(f"| {t}")), None) for t in fresh}
    fails = int(not all(dev_ok.values()))
    fresh_untouched = {t: not any(("research_v5" in j or "research_v3" in j) for j in v) for t, v in
                       fresh_status.items()}
    return dict(n_checks=len(dev) + len(fresh), n_fail=fails, dev_tasks_in_V5=dev_ok, fresh_ledger=fresh_status,
                fresh_untouched_by_V3_V5=fresh_untouched, fresh_license_rows=lic,
                rule="W3 uses only the 8 V5 development tasks; they are never called fresh confirmation")


def c06(u):
    p = ROOT / "research_v6" / "results" / "W0" / "NOVELTY_MATRIX_V6.md"
    txt = p.read_text() if p.exists() else ""
    return dict(n_checks=1, n_fail=int("PARTIAL PASS" not in txt), verdict_text="PARTIAL PASS",
                note="appendices of nearest papers not fully read; T8/T9 claims dropped (Certify-or-Refuse overlap)")


def unit(u):
    return dict(u, **{"C0-01": c01, "C0-02": c02, "C0-03": c03, "C0-04": c04, "C0-05": c05,
                      "C0-06": c06}[u["test_id"]](u))

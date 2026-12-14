"""C0-01..C0-04 — common harness audit (V5.1 §3)."""
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from research_v5.common.core import ROOT, hash_array, make_rng, seed_of  # noqa: E402
from research_v5.common import lock as L  # noqa: E402
from research_v5.common.splits import check_isolation, split_hsvt  # noqa: E402

LEVEL = os.environ.get("V5_LEVEL", "full")
N = {"smoke": 0, "screening": 1, "full": 2}[LEVEL]
PROTECTED = ["ecl", "ops/kq.py", "bench", "experiments", "tests"]


def _git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True, timeout=60).stdout


def test_C0_01_repo_guard():
    ps = subprocess.run(["ps", "-eo", "cmd"], capture_output=True, text=True).stdout
    assert not any("kq.py loop" in l and "grep" not in l for l in ps.splitlines()), "old kq loop must stay OFF"
    base = _git("merge-base", "HEAD", "origin/main").strip()
    assert base, "cannot resolve origin/main"
    changed = _git("diff", "--name-only", base, "--", *PROTECTED).split()
    changed += _git("diff", "--name-only", "--", *PROTECTED).split()          # unstaged working tree
    changed += _git("diff", "--name-only", "--cached", "--", *PROTECTED).split()
    assert changed == [], f"protected paths changed: {changed}"


def test_C0_02_protocol_lock(tmp_path, monkeypatch):
    job = ROOT / "research_v5" / "results" / "_C0-02-toy"
    import shutil
    shutil.rmtree(job, ignore_errors=True)
    job.mkdir(parents=True)
    try:
        with pytest.raises(RuntimeError):
            L.lock(job, "S")                                   # protocol/analysis missing -> refuse
        (job / "protocol.md").write_text("# toy protocol\nalpha=.05\n")
        (job / "analysis.py").write_text("print('toy analysis')\n")
        rec = L.lock(job, "S")
        assert "research_v5/results/_C0-02-toy/protocol.md" in rec["files"]
        assert any(k.endswith("global_config.json") for k in rec["files"])
        assert any(k.startswith("research_v5/track_s/") for k in rec["files"])
        assert L.verify(job)[0]
        (job / "raw" / "full").mkdir(parents=True)
        (job / "raw" / "full" / "T.jsonl").write_text("{}\n")
        assert L.verify(job)[0]
        (job / "protocol.md").write_text("# toy protocol\nalpha=.10\n")      # edit after lock -> detected
        ok, bad = L.verify(job)
        assert not ok and any("protocol.md" in b for b in bad)
        with pytest.raises(RuntimeError):
            L.require(job)
        with pytest.raises(RuntimeError):
            L.lock(job, "S")                                   # cannot re-lock over existing full results
    finally:
        shutil.rmtree(job, ignore_errors=True)


def test_C0_03_split_isolation():
    rng = make_rng(51_000_000, "COMMON", "C0-03", 0)
    ids = np.repeat(np.arange(25), 4)                          # 100 rows, 25 synthetic subjects
    sp = split_hsvt(100, rng, groups=ids)
    assert check_isolation(sp, 100, ids)
    for s in range((1, 100, 100)[N]):
        rng = make_rng(51_000_000, "COMMON", "C0-03", s + 1)
        n = int(rng.integers(50, 3000))
        g = rng.integers(0, max(5, n // 7), n)
        sp = split_hsvt(n, rng, groups=g)
        assert check_isolation(sp, n, g)
        assert all(len(sp[k]) > 0 for k in "HSVT") or n < 40


def test_C0_04_reproducibility():
    from research_v5.experiments.e_jobs import crb_unit
    from research_v5.experiments.p_jobs import designs as pd, p_task
    from research_v5.experiments.s_jobs import designs as sd, s_task
    assert seed_of(1, "E", "x", 0) == seed_of(1, "E", "x", 0) != seed_of(1, "E", "x", 1)
    keep = ("data_hash", "path_specs", "selected_specs", "T_huber_gain", "certified", "cert_rows", "T_rmse_patch")
    for r in range(3):                                         # 3 CRB units twice
        u = dict(job_id="C0-04", test_id="E2-01", design_id="moderate|n=500", replicate_id=r, level="c0",
                 n_update=500, base="lgb", struct="const", signal="moderate")
        a, b = crb_unit(dict(u)), crb_unit(dict(u))
        assert {k: a[k] for k in keep} == {k: b[k] for k in keep}
    n_units = (3, 100, 100)[N]
    pdes, sdes = pd(), sd("smoke")
    for i in range(n_units):                                   # cheap units of every other registered job twice
        t = dict(design=pdes[i % len(pdes)], level="c0", reps=[i])
        assert _strip(p_task(t)) == _strip(p_task(t))
        t = dict(design=sdes[i % len(sdes)], level="c0", reps=[i])
        assert _strip(s_task(t)) == _strip(s_task(t))


def _strip(rows):
    return json.dumps([{k: v for k, v in r.items() if k not in ("runtime_s",)} for r in rows], sort_keys=True,
                      default=str)

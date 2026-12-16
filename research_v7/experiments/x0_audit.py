"""X0 — V7 audit (X0-03 scans executable .py code only: metadata scans like V4-R0-DATA/C0-05 list names without loading labels): X0-01 protected paths (V6 locks still verify, V6 results untouched since the V6 final commit);
X0-02 V7 lock behaviour (toy); X0-03 data ledger (X4 untouched tasks not referenced by any V3-V7 code or result before X4);
X0-04 novelty matrix exists (PARTIAL by construction)."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from research_v7.common.core import ROOT

ALLOW = {"research_v1/jobs/G0-D/select.py": "G0-D rejection list ('no regime fit'); no data loaded"}
UNTOUCHED = ("superconductivity", "physiochemical_protein", "grid_stability", "cpu_activity")


def units(level):
    return [dict(test_id=t, unit_id=t, level=level) for t in ("X0-01", "X0-02", "X0-03", "X0-04")]


def _sh(*a):
    return subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True).stdout


def unit(u):
    t = u["test_id"]
    nc = nf = 0
    ex = {}
    if t == "X0-01":
        for j in ("W0-AUDIT", "W1-CORRECTNESS", "W2-SYNTH", "W3-DEV"):
            out = subprocess.run([sys.executable, "-c", f"from research_v6.common.lock import verify; "
                                  f"print(verify('research_v6/results/{j}')[0])"], cwd=ROOT, capture_output=True,
                                 text=True).stdout.strip()
            nc += 1
            nf += out != "True"
            ex[j] = out
        dirty = _sh("git", "status", "--porcelain", "research_v6/results", "research_v6/common", "research_v6/saber",
                    "ecl", "research_v5/results")
        nc += 1
        nf += bool(dirty.strip())
        ex["dirty"] = dirty[:300]
    elif t == "X0-02":
        import json
        import shutil
        import tempfile
        from research_v7.common import lock as L
        d = Path(tempfile.mkdtemp(dir=ROOT / "research_v7" / "results"))
        try:
            (d / "protocol.md").write_text("toy"); (d / "analysis.py").write_text("# toy")
            L.lock(d, "x1_correctness"); a = L.verify(d)[0]
            (d / "protocol.md").write_text("toy2"); b = L.verify(d)[0]
            (d / "protocol.md").write_text("toy"); c = L.verify(d)[0]
            (d / "raw" / "full").mkdir(parents=True); (d / "raw" / "full" / "x.jsonl").write_text(json.dumps({}))
            try:
                L.lock(d, "x1_correctness"); e = False
            except RuntimeError:
                e = True
            res = [a is True, b is False, c is True, e]
        finally:
            shutil.rmtree(d)
        nc, nf = 4, 4 - sum(res)
    elif t == "X0-03":
        hits = {}
        for s in UNTOUCHED:
            g = _sh("git", "grep", "-l", s, "--", "research_v3/*.py", "research_v4/*.py", "research_v5/*.py",
                    "research_v6/*.py", "research_v7/*.py", "research_v1/*.py", "experiments/*.py", "bench/*.py")
            g = [x for x in g.splitlines() if x not in ALLOW and not x.endswith(("x0_audit.py", "x4_confirmation.py",
                                                               "audit_v6.py", "w0_audit.py"))]
            hits[s] = g
            nc += 1
            nf += bool(g)
        ex["code_hits"] = hits
    elif t == "X0-04":
        p = ROOT / "research_v7/results/X0-AUDIT/NOVELTY_MATRIX_V7.md"
        nc, nf = 1, int(not (p.exists() and "PARTIAL_PASS" in p.read_text()))
    return dict(test_id=t, unit_id=u["unit_id"], n_checks=nc, n_fail=int(nf), **ex)

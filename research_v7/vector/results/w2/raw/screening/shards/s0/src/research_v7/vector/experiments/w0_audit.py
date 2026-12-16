"""W0 — C0-01..C0-06 audits (deterministic; one unit each)."""
from __future__ import annotations

import hashlib
import math
import subprocess

import numpy as np

from research_v7.vector.core import noise_ball as NB
from research_v7.vector.protocols.lock import ROOT, VEC

PROTECTED = ["ecl", "ops/kq.py", "research_v1", "research_v2", "research_v3", "research_v4", "research_v5",
             "research_v6", "research_v7/common", "research_v7/saberx", "research_v7/experiments", "research_v7/results",
             "research_v7/protocol"]


def _git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True).stdout


def c01():
    head = _git("rev-parse", "HEAD").strip()
    changed = [l[3:] for l in _git("status", "--porcelain", "--untracked-files=all").splitlines()]
    outside = [p for p in changed if not p.startswith("research_v7/vector/")]
    prot = [p for p in PROTECTED if _git("diff", "--name-only", "HEAD", "--", p).strip()]
    return dict(head=head, changed_outside_vector=outside, protected_modified=prot,
                ok=not outside and not prot and len(head) == 40)


def c02():
    t = (VEC / "reports" / "reconciliation.md").read_text()
    v6 = (ROOT / "research_v6" / "STATUS_V6.md").exists()
    return dict(ok=v6 and "executed" in t and "0b3b08f" in t, v6_status_present=v6)


def c03():
    t = (VEC / "reports" / "prior_art.md").read_text()
    return dict(ok="no unresolved theorem duplicate" in t and t.count("| ") > 20)


def c04():
    t = (VEC / "reports" / "theorems.md").read_text()
    secs = ["## T1", "## T2", "## T3", "## T4", "## T5", "## T6", "## T7", "## T10", "## T13", "## T14", "## T15",
            "## T8 / T12 status"]
    miss = [s for s in secs if s not in t]
    worst = []
    for alpha in (0.05, 0.025, 0.01, 0.001):
        lt = math.log(1 / alpha)
        for k in range(1, 65):
            c3, c3s = NB.c_t3(alpha, 0.5, k), NB.c_t3opt(alpha, 0.5, k)
            hkz = 0.5 * math.sqrt(k + 2 * math.sqrt(k * lt) + 2 * lt)
            worst.append((c3s - min(c3, hkz), alpha, k))
    w = max(worst)
    ray2 = NB.z_onesided(0.05, 0.5, 2) < NB.c_t3opt(0.05, 0.5, 1)
    return dict(ok=not miss and w[0] <= 1e-12 and ray2, missing=miss, max_excess_over_min_T3_HKZ=w, ray2_better=ray2)


def c05():
    t = (VEC / "reports" / "data_audit.md").read_text()
    return dict(ok="W4 is NOT runnable" in t and "44974" in t and "44975" in t)


def c06():
    man = {}
    for line in (VEC / "protocols" / "MANIFEST.sha256").read_text().splitlines():
        h, name = line.split(None, 1)
        man[name.strip()] = h
    loc = {n: (VEC / "protocols" / n if (VEC / "protocols" / n).exists() else VEC / "reference_pkg" / n)
           for n in man if not n.endswith(".pdf")}             # the PDF was not copied into the repo
    bad = [n for n, p in loc.items() if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != man[n]]
    return dict(ok=not bad, mismatched=bad, n_checked=len(loc))


FN = {"C0-01": c01, "C0-02": c02, "C0-03": c03, "C0-04": c04, "C0-05": c05, "C0-06": c06}


def units(level):
    return [dict(test_id=t, unit_id=t, level=level, cost=1) for t in FN]


def unit(u):
    return FN[u["test_id"]]()

"""Shared pre-registered analysis helpers for V6 (exact one-sided 95% Clopper-Pearson)."""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from research_v6.common.core import cp_lower, cp_upper


def load(job_dir, level):
    p = Path(job_dir) / "raw" / level
    rows = []
    for f in sorted(p.glob("*.jsonl")):
        rows += [json.loads(l) for l in open(f)]
    return rows


def invariant(rows):
    n = sum(r.get("n_checks", 0) for r in rows)
    k = sum(r.get("n_fail", 0) for r in rows)
    bad = sum(r["status"] != "ok" for r in rows)
    return dict(n=n, fail=k, failed_units=bad, verdict="PASS" if (k == 0 and bad == 0 and n > 0) else "FAIL")


def rate_upper(rows, limit, key_n="n_checks", key_k="n_fail"):
    n = sum(r.get(key_n, 0) for r in rows)
    k = sum(r.get(key_k, 0) for r in rows)
    bad = sum(r["status"] != "ok" for r in rows)
    ub = cp_upper(k, n)
    return dict(n=n, k=k, rate=k / n if n else None, cp_upper95=ub, limit=limit, failed_units=bad,
                verdict="PASS" if (n > 0 and bad == 0 and ub <= limit) else "FAIL")


def rate_lower(n, k, limit):
    lb = cp_lower(k, n)
    return dict(n=n, k=k, rate=k / n if n else None, cp_lower95=lb, limit=limit,
                verdict="PASS" if n > 0 and lb >= limit else "FAIL")


def by(rows, *keys):
    g = defaultdict(list)
    for r in rows:
        g[tuple(r.get(k) for k in keys)].append(r)
    return g


def write(job_dir, level, summary, verdict):
    d = Path(job_dir)
    (d / f"summary_{level}.json").write_text(json.dumps(summary, indent=1, sort_keys=True, default=str))
    (d / f"verdict_{level}.json").write_text(json.dumps(verdict, indent=1, sort_keys=True))

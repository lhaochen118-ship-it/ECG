"""Small helpers for analysis scripts: Wilson CI formatting, markdown tables, verdict files."""
import json
from research_v2.lib.eproc import wilson


def rate(k, n):
    lo, hi = wilson(k, n)
    return f"{k}/{n} ({k / n:.3f}; {lo:.3f}-{hi:.3f})" if n else "-"


def calibrated(k, n, alpha=.05):
    return wilson(k, n)[0] <= alpha


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def write_verdict(path, job, verdict, **kw):
    json.dump(dict(job_id=job, verdict=verdict, **kw), open(path, "w"), indent=1,
              default=lambda o: o.item() if hasattr(o, "item") else str(o))

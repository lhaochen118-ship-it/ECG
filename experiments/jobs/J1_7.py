"""J1.7 — graded lesion curve. Reduce-only: its rows are produced by J1.3 units (same fitted models, no extra compute)."""
import numpy as np

REDUCE_FROM = "J1.3"


def units(cfg):
    return []


def run(u):
    raise RuntimeError("J1.7 is reduce-only")


def reduce(rows, cfg):
    rows = [r for r in rows if r.get("job") == "J1.7"]
    tab = {}
    for r in rows:
        tab.setdefault(str(r["sigma"]), {}).setdefault(r["k"], []).append(r["lesion_damage"])
    tab = {s: {k: float(np.mean(v)) for k, v in d.items()} for s, d in tab.items()}
    lo = tab.get("0.5", {})
    hi = tab.get("4.0", {})
    graded_low = bool(lo) and lo.get("0", 0) >= lo.get("T/2", 0) >= lo.get("T", 0)
    spread = lambda d: (max(d.values()) - min(d.values())) if d else float("nan")
    flat_high = bool(hi) and spread(hi) < spread(lo)
    return dict(gate=None, result="SUPPORT" if graded_low and flat_high else "NOT_SUPPORTED",
                table=tab, rule="damage decreases with k at low sigma; nearly flat at high sigma")

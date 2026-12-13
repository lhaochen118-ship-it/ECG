"""R0-REPRO comparison -> compare.json (exact match per unit; cross-platform probe descriptive)."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]


def load(p, key):
    out = {}
    if not Path(p).exists(): return out
    for l in open(p):
        r = json.loads(l); out[tuple(r["unit"])] = r
    return out


def main():
    res = {}
    old = load(ROOT / "research_v1/jobs/D10-C/raw/full.jsonl", "unit"); new = load(HERE / "raw/d10_repro.jsonl", "unit")
    arms = ["B0_row_eproc", "B2_cluster_boot", "M1_unit_eproc", "B1_unitsplit_row_eproc"]
    mism = [u for u in new if any(new[u].get(a) != old[u].get(a) for a in arms) or new[u]["status"] != old[u]["status"]]
    summ = {}
    for des in ("C05_N05_1to50", "C04_dup_imb"):
        for tag, src in (("old", old), ("new", new)):
            rows = [r for u, r in src.items() if u[0] == des and r["status"] == "ROW"]
            summ[f"{des}:{tag}"] = {a: sum(bool(r[a]["false"]) for r in rows) for a in arms} | {"rows": len(rows)}
    res["d10"] = dict(units_new=len(new), units_expected=4000, mismatches=len(mism), first_mismatches=[list(u) for u in mism[:5]],
                      failures_new=sum(r["status"] != "ROW" for r in new.values()), false_counts=summ)
    old4 = load(ROOT / "research_v1/jobs/D04-C/raw/synth.jsonl", "unit")
    for tag, p in (("kaggle", HERE / "raw/d04_kaggle_synth.jsonl"), ("local_probe", HERE / "raw/d04_local_probe.jsonl")):
        new4 = load(p, "unit")
        if not new4: res["d04_" + tag] = "missing"; continue
        exact = sum(new4[u].get("risk") == old4[u].get("risk") and new4[u].get("capture") == old4[u].get("capture") for u in new4)
        rel = [abs(new4[u]["risk"] - old4[u]["risk"]) / abs(old4[u]["risk"]) for u in new4 if new4[u].get("risk") is not None]
        res["d04_" + tag] = dict(units=len(new4), exact=exact, max_rel_diff_risk=max(rel) if rel else None,
                                 failures=sum(r["status"] != "ROW" for r in new4.values()))
    json.dump(res, open(HERE / "compare.json", "w"), indent=1); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()

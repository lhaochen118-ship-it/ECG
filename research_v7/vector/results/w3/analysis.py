"""Frozen W3 analysis (pass conditions in protocol.md). Usage: python analysis.py <level>."""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import beta

D = Path(__file__).resolve().parent
ROOT = D.parents[3]
PRIMARY = "vec_R2.0_e0.02"
TEMPORAL = ("bike_sharing_dc", "wind_ireland")
NONTEMP = ("moneyball", "diamonds", "house_prices_ames", "employee_salaries", "qsar_tid_11", "california_housing")


def cpu(k, n):
    return 1.0 if n == 0 or k >= n else float(beta.ppf(0.975, k + 1, n - k))


def main(level="full"):
    rows = [json.loads(l) for l in (D / "raw" / level / "rows.jsonl").read_text().splitlines()]
    errs = [r["unit"]["unit_id"] + ": " + r["err"] for r in rows if r["err"]]
    rows = [r for r in rows if r["err"] is None]
    real = defaultdict(list)
    semi = {}
    for r in rows:
        u, o = r["unit"], r["out"]
        if u["fam"] == "real":
            real[(u["design"], u["task"])].append(o)
        else:
            semi[(u["stype"], u["nV"])] = o
    tasks = {}
    for (des, task), os_ in sorted(real.items()):
        arms = sorted(os_[0]["arms"])
        med = {a: float(np.median([o["arms"][a]["gain_te"] for o in os_])) for a in arms}
        dep = {a: int(sum(o["arms"][a]["deploy"] for o in os_)) for a in arms}
        harm = {a: int(sum(o["arms"][a]["deploy"] and o["arms"][a]["gain_te"] < 0 for o in os_)) for a in arms}
        tasks[f"{des}|{task}"] = dict(n=len(os_), median_gain=med, deploys=dep, harmful=harm,
                                      cmm_median=float(np.median([o["cmm_gain_te"] for o in os_])),
                                      oracle_median=float(np.median([o["oracle_cand_gain_te"] for o in os_])))
    w3b = {}
    for (des, task), os_ in sorted(real.items()):
        if "w3b_arms" not in os_[0]:
            continue
        for a in os_[0]["w3b_arms"]:
            g = [o["w3b_arms"][a]["gain_te"] for o in os_]
            w3b.setdefault(a, {})[f"{des}|{task}"] = dict(median=float(np.median(g)),
                                                          deploys=int(sum(o["w3b_arms"][a]["deploy"] for o in os_)),
                                                          harmful=int(sum(o["w3b_arms"][a]["deploy"] and o["w3b_arms"][a]["gain_te"] < 0 for o in os_)))
    t = {}
    for tid, des in (("R3-01", "E3"), ("R3-02", "E3b")):
        t[tid] = all(tasks[f"{des}|{k}"]["harmful"][PRIMARY] <= 1 for k in TEMPORAL if f"{des}|{k}" in tasks)
    eight = [f"IID|{k}" for k in NONTEMP] + [f"E3b|{k}" for k in TEMPORAL]
    pos = [k for k in eight if k in tasks and tasks[k]["median_gain"][PRIMARY] > 0]
    t["R3-03"] = len(pos) >= 5
    wins = [k for k in eight if k in tasks and tasks[k]["median_gain"][PRIMARY] > tasks[k]["median_gain"]["cand_retrain_HS"]]
    t["R3-05"] = len(wins) >= 2
    st = {}
    for typ in ("none", "select", "gap", "null_shift"):
        ks = [k for k in semi if k[0] == typ]
        d = np.concatenate([semi[k]["methods"]["vec"]["d"] for k in ks]) if ks else np.zeros(0)
        g = np.concatenate([semi[k]["methods"]["vec"]["g"] for k in ks]) if ks else np.zeros(0)
        harm = int(np.sum((d == 1) & (g <= 0)))
        e5 = semi.get((typ, 500))
        pw = float(np.mean((np.array(e5["methods"]["vec"]["d"]) == 1) & (np.array(e5["methods"]["vec"]["g"]) > 0))) if e5 else 0.0
        comp = {m: float(np.mean((np.array(e5["methods"][m]["d"]) == 1) & (np.array(e5["methods"][m]["g"]) > 0)))
                for m in e5["methods"]} if e5 else {}
        ok = cpu(harm, len(d)) <= 0.06 and (typ == "null_shift" or pw >= 0.5)
        st[typ] = dict(harmful=harm, n=len(d), harmful_cpu=cpu(harm, len(d)), power_500=pw, power_500_all=comp, ok=ok)
    t["R3-04"] = sum(v["ok"] for v in st.values()) >= 3
    x3 = {}
    p = ROOT / "research_v7" / "results" / "X3-DEV" / "raw" / "full" / "X3-DEV.jsonl"
    if p.exists():
        for l in p.read_text().splitlines():
            r = json.loads(l)
            x3[r["unit_id"]] = r["cmm"]["betting"]
    match = tot = 0
    for r in rows:
        u, o = r["unit"], r["out"]
        if u["fam"] != "real":
            continue
        ref = x3.get(f"{u['design']}|{u['task']}|{u['seed']}")
        if ref is None:
            continue
        tot += 1
        match += ref["selected"] == o["cmm_betting_selected"] and abs(ref["gain_T"] - o["cmm_huber_gain_te"]) <= 1e-9
    t["R3-08"] = not errs and tot > 0 and match >= 0.95 * tot
    t["R3-06"] = "REPORTED"
    t["R3-07"] = "REPORTED"
    gate = all(t[k] is True for k in ("R3-03", "R3-04", "R3-05", "R3-08"))
    out = dict(level=level, verdict="PASS" if gate else "FAIL", tests=t, tasks=tasks, semi=st, positive_tasks=pos,
               wins_vs_retrain=wins, x3_match=(match, tot), errors=errs, w3b=w3b,
               w3b_positive8={a: sum(v.get(k, {}).get("median", 0) > 0 for k in eight) for a, v in w3b.items()})
    (D / f"summary_{level}.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    L = [f"# VECTOR W3 — {level} (DEVELOPMENT replay, frozen analysis)", "", f"**GATE_W3: {out['verdict']}**", "",
         "| test | result |", "|---|---|"] + [f"| {k} | {v if isinstance(v, str) else ('PASS' if v else 'NEG')} |"
                                            for k, v in sorted(t.items())]
    arms = ["vec_R2.0_e0.02", "vec_batch", "vec_ball", "vec_const_phi", "scalar_V5", "cand_retrain_HS"]
    L += ["", "## Median TE gain (primary loss) over seeds; deploys/harmful for the primary", "",
          "| design/task | " + " | ".join(arms) + " | CMM | oracle cand | primary dep/harm |", "|---" * (len(arms) + 4) + "|"]
    for k, v in tasks.items():
        L.append(f"| {k} | " + " | ".join(f"{v['median_gain'][a]:.5f}" for a in arms) +
                 f" | {v['cmm_median']:.5f} | {v['oracle_median']:.5f} | {v['deploys'][PRIMARY]}/{v['harmful'][PRIMARY]} |")
    L += ["", "## R3-06 sensitivity (deploys over all real units)", ""]
    for a in sorted(next(iter(tasks.values()))["deploys"]) if tasks else []:
        if a.startswith("vec_R"):
            L.append(f"- {a}: deploys {sum(v['deploys'][a] for v in tasks.values())}, harmful "
                     f"{sum(v['harmful'][a] for v in tasks.values())}")
    L += ["", "## R3-04 semi-synthetic", "", "```", json.dumps(st, indent=1), "```",
          "", f"R3-08 X3 CMM match: {match}/{tot}", "", "## W3b variants (D-033 follow-up, DEVELOPMENT)", "",
          "| variant | positive medians /8 | deploys | harmful |", "|---|---|---|---|"]
    for a, v in w3b.items():
        L.append(f"| {a} | {out['w3b_positive8'][a]} | {sum(x['deploys'] for x in v.values())} | "
                 f"{sum(x['harmful'] for x in v.values())} |")
    L += ["", "| variant | " + " | ".join(sorted(tasks)) + " |", "|---" * (len(tasks) + 1) + "|"]
    for a, v in w3b.items():
        L.append(f"| {a} | " + " | ".join(f"{v[k]['median']:.5f} ({v[k]['deploys']}/{v[k]['harmful']})" for k in sorted(tasks)) + " |")
    (D / f"REPORT_{level}.md").write_text("\n".join(L) + "\n")
    print(out["verdict"], t)


if __name__ == "__main__":
    main(*sys.argv[1:])

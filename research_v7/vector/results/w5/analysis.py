"""Frozen W5 analysis (registered with protocol.md before any W5 result). usage: python analysis.py <level>"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import beta

D = Path(__file__).resolve().parent
ROOT = D.parents[3]
PRIMARY = "vec5_eb_pop"
SECONDARY = ("vec5_eb_pop_sigS", "vec5_bins_eb_pop", "vec5_bins_batch", "vec5_union_batch", "vec5_clip_batch")


def cp_upper(k, n, a=0.05):
    return 1.0 if k >= n else float(beta.ppf(1 - a, k + 1, n - k))


def main(level):
    rows = [json.loads(l) for l in open(D / "raw" / level / "rows.jsonl")]
    errs = [r for r in rows if r["err"]]
    real = [r["out"] for r in rows if r["out"] and r["unit"]["fam"] == "real"]
    lem = [r["out"] for r in rows if r["out"] and r["unit"]["fam"] == "lemma"]
    by = {}
    for o in real:
        by.setdefault((o["design"], o["task"]), []).append(o)
    arms = (PRIMARY,) + SECONDARY
    tab = {}
    for key, os_ in sorted(by.items()):
        for a in arms:
            g = [o["arms"][a]["gain_te"] for o in os_]
            dep = [o["arms"][a]["deploy"] for o in os_]
            tab.setdefault(a, {})["|".join(key)] = dict(
                n=len(os_), deploys=int(sum(dep)), harmful=int(sum(d and x < 0 for d, x in zip(dep, g))),
                median=float(np.median(g)), mean=float(np.mean(g)))
    # lemma
    lt = {}
    for o in lem:
        k = f'{o["design"]}|{o["task"]}'
        x = lt.setdefault(k, dict(miss=0, reps=0, miss_b=0, miss_q=0, tb_eb=[], tb_range=o["tb_range"],
                                  sd_d=o["sd_d"], Mk=o["Mk"], m=o["m"]))
        x["miss"] += o["miss"]; x["reps"] += o["reps"]; x["miss_b"] += o["miss_b"]; x["miss_q"] += o["miss_q"]
        x["tb_eb"].append(o["tb_eb_median"])
    for x in lt.values():
        x["cp_upper"] = cp_upper(x["miss"], x["reps"])
        x["tb_eb"] = float(np.median(x["tb_eb"]))
    t = {}
    t["W5-01"] = bool(lt) and all(x["cp_upper"] <= 0.02 for x in lt.values())
    t["W5-02"] = all(v["harmful"] <= 1 for v in tab[PRIMARY].values())
    temporal = [k for k in tab[PRIMARY] if not k.startswith("IID")]
    half = lambda v: v["deploys"] >= max(1, v["n"] / 2)                               # noqa: E731
    t["W5-03"] = sum(half(tab[PRIMARY][k]) and tab[PRIMARY][k]["median"] > 0 for k in temporal) >= 1
    eight = [k for k in tab[PRIMARY] if k.startswith("IID") or k.startswith("E3b")]
    t["W5-04"] = sum(tab[PRIMARY][k]["median"] > 0 for k in eight) >= 5
    flags = {a: [k for k, v in tab[a].items() if v["harmful"] > 1] for a in SECONDARY}
    t["W5-05"] = not any(flags.values())
    t["W5-06"] = "REPORTED"
    # W5-07 reproduction vs W3 full rows
    def _w3(path):
        w = {}
        if path.exists():
            for l in open(path):
                r = json.loads(l)
                if r["out"] and r["unit"]["fam"] == "real":
                    w[(r["out"]["design"], r["out"]["task"], r["out"]["seed"])] = r["out"]["w3b_arms"]["vecb_clip_batch"]
        return w
    w3r = _w3(ROOT / "research_v7/vector/results/w3/raw/recheck_final_code/rows.jsonl")
    w3s = _w3(ROOT / "research_v7/vector/results/w3/raw/full/rows.jsonl")
    key = lambda o: (o["design"], o["task"], o["seed"])                                # noqa: E731
    match = [w3r[key(o)]["a"] == o["arms"]["vec5_clip_batch"]["a"] for o in real if key(o) in w3r]
    tol = [w3s[key(o)]["deploy"] == o["arms"]["vec5_clip_batch"]["deploy"] and
           abs(w3s[key(o)]["gain_te"] - o["arms"]["vec5_clip_batch"]["gain_te"]) <= 1e-6
           for o in real if key(o) in w3s]
    t["W5-07"] = bool(match) and all(match) and bool(tol) and all(tol)
    cls = {}
    for a in arms:
        good = sum(half(v) and v["median"] > 0 for v in tab[a].values())
        if any(v["harmful"] > 1 for v in tab[a].values()):
            cls[a] = "FAIL"
        elif good >= 2:
            cls[a] = "STRONG_POS"
        elif good == 1:
            cls[a] = "POS"
        elif sum(v["deploys"] for v in tab[a].values()):
            cls[a] = "MILD_NEG"
        else:
            cls[a] = "NEG"
    diag = {}
    for key, os_ in sorted(by.items()):
        dg = [o["diag"] for o in os_]
        diag["|".join(key)] = dict(sd_d_med=float(np.median([np.median(d["sd_d"]) for d in dg])),
                                   Mk_med=float(np.median([np.median(d["Mk"]) for d in dg])),
                                   tb_range=float(np.median([d["tb_range"] for d in dg])),
                                   tb_eb_max=float(np.median([max(d["tb_eb"]) for d in dg])),
                                   plug_max=float(np.median([max(d["plug_t1"]) for d in dg])),
                                   pen_min=float(np.median([min(d["pen_t1"]) for d in dg])),
                                   m_needed=float(np.median([min([x for x in d.get("m_needed", []) if x] or [np.inf])
                                                             for d in dg])))
    valid = t["W5-01"] and t["W5-02"] and t["W5-05"] and t["W5-07"]
    summ = dict(level=level, errors=len(errs), tests=t, gate_valid=valid, gate_utility=t["W5-03"], classes=cls,
                arms=tab, lemma=lt, diag=diag, repro=dict(exact_vs_recheck=(int(sum(match)), len(match)), tol_vs_stored=(int(sum(tol)), len(tol))), harmful_flags=flags)
    (D / f"summary_{level}.json").write_text(json.dumps(summ, indent=1))
    L = [f"# VECTOR W5 — {level} (DEVELOPMENT, frozen analysis)", "",
         f"**GATE_W5_VALID: {'PASS' if valid else 'FAIL'} · GATE_W5_UTILITY: {'PASS' if t['W5-03'] else 'FAIL'}** "
         f"(errors: {len(errs)})", "", "| test | result |", "|---|---|"]
    L += [f"| {k} | {v if isinstance(v, str) else ('PASS' if v else 'NEG')} |" for k, v in t.items()]
    L += ["", "## D-033 class per arm", ""] + [f"- {a}: **{c}**" for a, c in cls.items()]
    keys = sorted(next(iter(tab.values())))
    L += ["", "## Median TE gain (deploys/harmful) per design-task", "",
          "| arm | " + " | ".join(keys) + " |", "|---" * (len(keys) + 1) + "|"]
    for a in arms:
        L.append(f"| {a} | " + " | ".join(f"{tab[a][k]['median']:.5f} ({tab[a][k]['deploys']}/{tab[a][k]['harmful']})"
                                          for k in keys) + " |")
    L += ["", "## W5-01 lemma coverage", "", "| task | m | reps | miss (b/Q) | CP upper | t_b EB (median max) | t_b range | sd(d) | M_k |",
          "|---|---|---|---|---|---|---|---|---|"]
    for k, x in sorted(lt.items()):
        L.append(f"| {k} | {x['m']} | {x['reps']} | {x['miss']} ({x['miss_b']}/{x['miss_q']}) | {x['cp_upper']:.4f} | "
                 f"{x['tb_eb']:.4f} | {x['tb_range']:.4f} | {np.round(x['sd_d'], 3).tolist()} | {np.round(x['Mk'], 3).tolist()} |")
    L += ["", "## W5-06 diagnostics (medians over seeds)", "",
          "| design-task | sd(d) | M_k | t_b range | t_b EB (max k) | best plug-in (t=1) | min 2·pen (t=1) | m needed (EB pop) |", "|---|---|---|---|---|---|---|---|"]
    for k, x in diag.items():
        L.append(f"| {k} | {x['sd_d_med']:.4f} | {x['Mk_med']:.3f} | {x['tb_range']:.4f} | {x['tb_eb_max']:.4f} | "
                 f"{x['plug_max']:.5f} | {x['pen_min']:.5f} | {x['m_needed']:.3g} |")
    L += ["", f"W5-07: exact vs W3 recheck (final code) {sum(match)}/{len(match)}; vs stored W3 full (deploy same, |d gain| <= 1e-6) {sum(tol)}/{len(tol)}"]
    (D / f"REPORT_{level}.md").write_text("\n".join(L) + "\n")
    print("VALID" if valid else "INVALID", "UTILITY" if t["W5-03"] else "NO_UTILITY", t, cls)


if __name__ == "__main__":
    main(sys.argv[1])

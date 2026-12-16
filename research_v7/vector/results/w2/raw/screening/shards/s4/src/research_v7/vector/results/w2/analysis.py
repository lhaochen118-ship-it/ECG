"""Frozen W2 analysis (written and locked before any full W2 result). Usage: python analysis.py <level>
Reads raw/<level>/rows.jsonl, writes summary_<level>.json + REPORT_<level>.md. Exact two-sided 95% Clopper–Pearson.

Definitions (per replicate, method X):
  deploy d; realised gain g = exact Delta_U of the deployed predictor (0 if fallback); oracle = max_A Delta_U.
  harmful  = d and g <= 0                       (false certification; on null cells every deployment is harmful)
  power    = d and g > 0, and for LCB methods (VECTOR) also l <= g + 1e-12 (valid certificate)
  noncover = d and g < l - 1e-12                (VECTOR only: the certified lower bound exceeded the true gain)
  capped label cost = smallest n_V in {100,250,500,1000,2000} with power >= .8, else the cap 2000 (spec: a non-
  certifying method costs the whole budget); label reduction = 1 - cost_vec / cost_comp.
Comparator validity (information-level, fixed in advance): scalar_V5 valid only without covariate shift
(N1, M1, W1, L1*, P1*, R1*); wltt valid only where the known ratio is bounded with overlap (unit flag);
saber_* valid in every in-scope cell (it simply cannot patch outside the support overlap); direct_target uses
labelled target data (SEPARATE information) and never enters a gate.
Gates (registry + DGP_MATRIX.gates; nothing tuned after results):
  G1 validity: vec (primary) harmful CP upper <= .06 on N1-N4 (every n_V), S1 (every n_V), O1_N1, P1 population
     (vec_pop: d and Delta_T <= 0; every m, n_V); noncover CP upper <= .06 for vec on every in-scope cell x n_V.
     Red flag: the same for any other VECTOR variant (vec_sel, vec_union, vec_t3, vec_colopt) on in-scope cells.
  G2 power: power(vec, M_j, n_V = 500) >= .8 for >= 3 of M1..M4.
  G3 vs SABER (best of sharp/gruss): in >= 2 of M1..M4, power gap >= .20 at n_V = 500 or label reduction >= 30%.
  G4 vs strongest valid comparator: in >= 2 of M1..M4, power gap >= .10 at n_V = 500 or label reduction >= 20%.
  GATE_W2 = G1 and G2 and G3 and G4 and no red flag.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import beta

D = Path(__file__).resolve().parent
NV = (100, 250, 500, 1000, 2000)
VEC = ("vec", "vec_sel", "vec_union", "vec_t3", "vec_colopt")
COMP = ("scalar_V5", "wltt", "saber_sharp", "saber_gruss")
NOSHIFT = {"N1", "M1", "W1", "L1", "L1_sig.05", "P1_m500", "P1_m2000", "P1_m10000", "R1_r8", "R1_r16", "R1_r32",
           "R1_K2", "R1_K8", "R1_K12"}
MCELLS = ("M1", "M2", "M3", "M4")
NULLS = ("N1", "N2", "N3", "N4")


def cpu(k, n):
    return 1.0 if n == 0 or k >= n else float(beta.ppf(0.975, k + 1, n - k))


def cpl(k, n):
    return 0.0 if k <= 0 else float(beta.ppf(0.025, k, n - k + 1))


def load(level):
    rows = [json.loads(l) for l in (D / "raw" / level / "rows.jsonl").read_text().splitlines()]
    errs = [r["unit"]["unit_id"] + ": " + r["err"] for r in rows if r["err"]]
    return [r for r in rows if r["err"] is None], errs


def core_table(rows):
    acc = defaultdict(lambda: defaultdict(list))
    meta = {}
    for r in rows:
        u, o = r["unit"], r["out"]
        if u["fam"] != "core":
            continue
        key = (u["variant"], u["nV"])
        meta[u["variant"]] = dict(test_id=u["test_id"], scope=o["scope"], wltt=o["wltt_applicable"], kind=u["kind"],
                                  cell=u["cell"])
        for k, d in o["methods"].items():
            for f in ("d", "g", "l"):
                acc[key][(k, f)] += d[f]
        for f in ("oracle", "t6_bound", "t6_eta", "pen_bias", "pen_noise", "geo_sel", "geo_union"):
            acc[key][f] += o[f]
        if "popg" in o:
            acc[key]["popg"] += o["popg"]
        acc[key]["elapsed"].append((o["elapsed_s"], len(o["oracle"])))
    tab = {}
    for (v, n), a in acc.items():
        e = {}
        oracle = np.array(a["oracle"])
        for k in VEC + COMP + ("vec_pop", "direct_target"):
            if (k, "d") not in a:
                continue
            d, g, l = (np.array(a[(k, f)], float) for f in ("d", "g", "l"))
            N = len(d)
            lcbm = k.startswith("vec")
            harm = int(np.sum((d == 1) & (g <= 0)))
            pw = (d == 1) & (g > 0) & ((l <= g + 1e-12) if lcbm else True)
            nc = int(np.sum((d == 1) & (g < l - 1e-12))) if lcbm else None
            e[k] = dict(n=N, deploy=float(d.mean()), harmful=harm, harmful_cpu=cpu(harm, N), power=float(pw.mean()),
                        power_cpl=cpl(int(pw.sum()), N), mean_gain=float(g.mean()),
                        regret=float(np.mean(oracle - g)), noncover=nc, noncover_cpu=None if nc is None else cpu(nc, N))
            if lcbm:
                dep = d == 1
                e[k]["lcb_over_oracle"] = float(np.mean(l[dep] / np.maximum(oracle[dep], 1e-12))) if dep.any() else None
        if "popg" in a:
            dd = np.array(a[("vec_pop", "d")])
            pg = np.array(a["popg"])
            k_ = int(np.sum((dd == 1) & (pg <= 0)))
            e["vec_pop"]["pop_false"] = k_
            e["vec_pop"]["pop_false_cpu"] = cpu(k_, len(dd))
            lp = np.array(a[("vec_pop", "l")])
            nc_ = int(np.sum((dd == 1) & (pg < lp - 1e-12)))
            e["vec_pop"]["pop_noncover"], e["vec_pop"]["pop_noncover_cpu"] = nc_, cpu(nc_, len(dd))
        g3 = np.array(a[("vec_t3", "g")])
        t6v = int(np.sum(g3 < np.array(a["t6_bound"]) - 1e-10))
        e["_t6"] = dict(violations=t6v, cpu=cpu(t6v, len(g3)), mean_eta=float(np.mean(a["t6_eta"])))
        e["_oracle_mean"] = float(oracle.mean())
        e["_pen"] = dict(bias=float(np.mean(a["pen_bias"])), noise=float(np.mean(a["pen_noise"])))
        e["_geo_sel"] = {x: a["geo_sel"].count(x) for x in sorted(set(a["geo_sel"]))}
        e["_geo_union"] = {x: a["geo_union"].count(x) for x in sorted(set(a["geo_union"]))}
        e["_sec_per_rep"] = float(sum(t for t, _ in a["elapsed"]) / max(1, sum(c for _, c in a["elapsed"])))
        tab[f"{v}|{n}"] = e
    return tab, meta


def label_cost(tab, v, k):
    for n in NV:
        e = tab.get(f"{v}|{n}", {}).get(k)
        if e and e["power"] >= 0.8:
            return n
    return NV[-1]


def valid_comps(v, meta):
    out = []
    if v in NOSHIFT:
        out.append("scalar_V5")
    if meta[v]["wltt"]:
        out.append("wltt")
    out += ["saber_sharp", "saber_gruss"]
    return out


def other_fams(rows):
    o1, j1, e2e = defaultdict(list), defaultdict(lambda: defaultdict(list)), defaultdict(lambda: defaultdict(list))
    for r in rows:
        u, o = r["unit"], r["out"]
        if u["fam"] == "o1":
            o1[u["cell"]] += list(zip(o["d"], o["g"], o["n_used"]))
        elif u["fam"] == "j1":
            k = (u["J"], u["h"], u["n"], u["kind"])
            j1[k]["lm"] += o["local_mass"]
            j1[k]["pl"] += o["pooled"]
            j1[k]["vec"] += o["vec"]
            j1[k]["bound"] = o["bound"]
        elif u["fam"] == "e2e":
            k = (u["cell"], u["nV"])
            for f in ("d", "g", "oracle_learned", "oracle_fixed"):
                e2e[k][f] += o[f]
    O1 = {}
    for c, z in o1.items():
        d, g, n = (np.array(x, float) for x in zip(*z))
        harm = int(np.sum((d == 1) & (g <= 0)))
        O1[c] = dict(n=len(d), deploy=float(d.mean()), harmful=harm, harmful_cpu=cpu(harm, len(d)),
                     mean_labels=float(n.mean()), power=float(np.mean((d == 1) & (g > 0))))
    J1 = {}
    for (J, h, n, kind), z in j1.items():
        lm, pl, vc = np.array(z["lm"]), np.array(z["pl"]), np.array(z["vec"])
        N = len(lm)
        ent = dict(n=N, local_mass=float(lm.mean()), local_se=float(lm.std(ddof=1) / np.sqrt(N)) if N > 1 else 0.0,
                   pooled=float(pl.mean()), vec=float(vc.mean()), bound=z["bound"])
        if kind == "null":
            for m_, arr in (("local_any", (lm > 0).astype(int)), ("pooled", pl), ("vec", vc)):
                k_ = int(arr.sum())
                ent[f"{m_}_harm_cpu"] = cpu(k_, N)
        else:
            ent["bound_ok"] = bool(ent["local_mass"] <= ent["bound"] + 3 * ent["local_se"] + 1e-12)
        J1[f"J{J}|h{h}|n{n}|{kind}"] = ent
    E2E = {}
    for (c, n), z in e2e.items():
        d, g = np.array(z["d"]), np.array(z["g"])
        ol, of = np.array(z["oracle_learned"]), np.array(z["oracle_fixed"])
        harm = int(np.sum((d == 1) & (g <= 0)))
        E2E[f"{c}|{n}"] = dict(n=len(d), deploy=float(d.mean()), power=float(np.mean((d == 1) & (g > 0))),
                               harmful=harm, harmful_cpu=cpu(harm, len(d)), mean_gain=float(g.mean()),
                               oracle_learned=float(ol.mean()), oracle_fixed=float(of.mean()),
                               regret_vs_learned=float(np.mean(ol - g)), regret_vs_fixed=float(np.mean(of - g)))
    return O1, J1, E2E


def gates(tab, meta, O1, J1, E2E):
    g = {}
    fails = []
    for v in NULLS + ("S1",):
        for n in NV:
            e = tab[f"{v}|{n}"]["vec"]
            if e["harmful_cpu"] > 0.06:
                fails.append(f"{v}|{n} harmful CP {e['harmful_cpu']:.4f}")
    if O1["N1"]["harmful_cpu"] > 0.06:
        fails.append(f"O1_N1 CP {O1['N1']['harmful_cpu']:.4f}")
    for v in ("P1_m500", "P1_m2000", "P1_m10000"):
        for n in NV:
            e = tab[f"{v}|{n}"]["vec_pop"]
            if e["pop_false_cpu"] > 0.06:
                fails.append(f"{v}|{n} pop false CP {e['pop_false_cpu']:.4f}")
    red = []
    for key, e in tab.items():
        v = key.split("|")[0]
        if meta[v]["scope"] != "in_scope":
            continue
        for k in VEC:
            if k not in e:
                continue
            bad = e[k]["noncover_cpu"] > 0.06 or (meta[v]["kind"] == "null" and e[k]["harmful_cpu"] > 0.06)
            if bad:
                (fails if k == "vec" else red).append(f"{key} {k} noncover {e[k]['noncover_cpu']:.4f} "
                                                      f"harm {e[k]['harmful_cpu']:.4f}")
    g["G1"] = dict(pass_=not fails, failures=fails[:50])
    pw = {v: tab[f"{v}|500"]["vec"]["power"] for v in MCELLS}
    g["G2"] = dict(pass_=sum(p >= 0.8 for p in pw.values()) >= 3, power_500=pw)
    s3, s4 = {}, {}
    for v in MCELLS:
        cv = label_cost(tab, v, "vec")
        sab = max(("saber_sharp", "saber_gruss"), key=lambda k: tab[f"{v}|500"][k]["power"])
        cs = min(label_cost(tab, v, "saber_sharp"), label_cost(tab, v, "saber_gruss"))
        gap = pw[v] - tab[f"{v}|500"][sab]["power"]
        red_ = 1 - cv / cs
        s3[v] = dict(gap=gap, label_reduction=red_, cost_vec=cv, cost_saber=cs, ok=gap >= 0.2 or red_ >= 0.3)
        vc = valid_comps(v, meta)
        best = max(vc, key=lambda k: tab[f"{v}|500"][k]["power"])
        cb = min(label_cost(tab, v, k) for k in vc)
        gap4 = pw[v] - tab[f"{v}|500"][best]["power"]
        red4 = 1 - cv / cb
        s4[v] = dict(strongest=best, valid=vc, gap=gap4, label_reduction=red4, cost_vec=cv, cost_comp=cb,
                     ok=gap4 >= 0.1 or red4 >= 0.2)
    g["G3"] = dict(pass_=sum(x["ok"] for x in s3.values()) >= 2, cells=s3)
    g["G4"] = dict(pass_=sum(x["ok"] for x in s4.values()) >= 2, cells=s4)
    g["red_flags"] = red[:50]
    g["GATE_W2"] = all(g[k]["pass_"] for k in ("G1", "G2", "G3", "G4")) and not red
    return g


def per_test(tab, meta, O1, J1, E2E, g):
    """Registry pass conditions -> PASS / NEG per test id (reporting; the gate is GATE_W2)."""
    t = {}

    def harm_ok(v):
        return all(tab[f"{v}|{n}"]["vec"]["harmful_cpu"] <= 0.06 for n in NV)

    def cov_ok(v):
        return all(tab[f"{v}|{n}"]["vec"]["noncover_cpu"] <= 0.06 for n in NV)
    for tid, v in (("V2-01", "N1"), ("V2-02", "N2"), ("V2-03", "N3"), ("V2-04", "N4")):
        t[tid] = harm_ok(v)
    for tid, v in (("V2-05", "M1"), ("V2-06", "M2"), ("V2-07", "M3"), ("V2-08", "M4")):
        t[tid] = cov_ok(v) and g["G2"]["power_500"][v] >= 0.8
    t["V2-09"] = cov_ok("W1")
    t["V2-10"] = cov_ok("H1") and all(tab[f"H1|{n}"]["_t6"]["cpu"] <= 0.06 for n in NV)
    t["V2-11"] = harm_ok("S1") and cov_ok("S1")
    t["V2-12"] = "REPORT_ONLY"
    t["V2-13"] = "REPORT_ONLY"
    t["V2-14"] = cov_ok("S4") and harm_ok("S4")
    t["V2-15"] = cov_ok("L1") and cov_ok("L1_sig.05")
    t["V2-16"] = all(tab[f"{v}|{n}"]["vec_pop"]["pop_false_cpu"] <= 0.06 for v in ("P1_m500", "P1_m2000", "P1_m10000")
                     for n in NV)
    t["V2-17"] = all(cov_ok(v) for v in ("R1_r8", "R1_r16", "R1_r32", "R1_K2", "R1_K8", "R1_K12"))
    t["V2-18"] = all(e.get("bound_ok", True) and e.get("pooled_harm_cpu", 0) <= 0.06 and e.get("vec_harm_cpu", 0) <= 0.06
                     for e in J1.values())
    t["V2-19"] = g["G2"]["pass_"] and g["G3"]["pass_"] and g["G4"]["pass_"]
    t["V2-20"] = O1["N1"]["harmful_cpu"] <= 0.06
    t["V2-21"] = all(e["harmful_cpu"] <= 0.06 for e in E2E.values())
    t["V2-22"] = all(tab[f"{v}|{n}"]["vec_colopt"]["noncover_cpu"] <= 0.06 for v in MCELLS + ("S1", "R1_r16")
                     for n in NV)
    t["V2-23"] = all(tab[f"{v}|{n}"][k]["noncover_cpu"] <= 0.06 for v in ("M4", "M4_samesign", "M1") for n in NV
                     for k in ("vec", "vec_sel", "vec_union"))
    return t


def main(level="full"):
    rows, errs = load(level)
    tab, meta = core_table(rows)
    O1, J1, E2E = other_fams(rows)
    g = gates(tab, meta, O1, J1, E2E)
    t = per_test(tab, meta, O1, J1, E2E, g)
    verdict = "PASS" if g["GATE_W2"] and not errs else "FAIL"
    out = dict(level=level, verdict=verdict, errors=errs, gates=g, tests=t, core=tab, o1=O1, j1=J1, e2e=E2E)
    (D / f"summary_{level}.json").write_text(json.dumps(out, indent=1, sort_keys=True, default=float) + "\n")
    L = [f"# VECTOR W2 — {level} (frozen analysis)", "", f"**GATE_W2: {verdict}**  (errors: {len(errs)})", ""]
    for k in ("G1", "G2", "G3", "G4"):
        L.append(f"- {k}: {'PASS' if g[k]['pass_'] else 'FAIL'}")
    L.append(f"- red flags: {len(g['red_flags'])}")
    L += ["", "## Per-test (registry pass condition)", "", "| test | result |", "|---|---|"]
    L += [f"| {k} | {v if isinstance(v, str) else ('PASS' if v else 'NEG')} |" for k, v in sorted(t.items())]
    L += ["", "## Moderate cells, n_V = 500 (power / harmful CP upper)", "",
          "| cell | " + " | ".join(VEC + COMP + ("direct_target",)) + " |", "|---" * (len(VEC) + len(COMP) + 2) + "|"]
    for v in MCELLS + ("W1", "H1", "S1", "S4", "L1", "M4_samesign"):
        e = tab[f"{v}|500"]
        L.append(f"| {v} | " + " | ".join(f"{e[k]['power']:.3f}/{e[k]['harmful_cpu']:.3f}" if k in e else "–"
                                         for k in VEC + COMP + ("direct_target",)) + " |")
    L += ["", "## Null cells, vec harmful CP upper by n_V", "", "| cell | " + " | ".join(map(str, NV)) + " |",
          "|---" * (len(NV) + 1) + "|"]
    for v in NULLS + ("S1", "S2", "S3"):
        L.append(f"| {v} | " + " | ".join(f"{tab[f'{v}|{n}']['vec']['harmful']}/{tab[f'{v}|{n}']['vec']['n']} "
                                         f"({tab[f'{v}|{n}']['vec']['harmful_cpu']:.4f})" for n in NV) + " |")
    L += ["", "## G3 / G4 detail", "", "```", json.dumps(dict(G3=g["G3"]["cells"], G4=g["G4"]["cells"]), indent=1,
                                                         default=float), "```", "",
          "## O1 (scheduled looks)", "", "```", json.dumps(O1, indent=1), "```", "",
          "## E2E (learned candidates)", "", "```", json.dumps(E2E, indent=1), "```"]
    if g["red_flags"] or g["G1"]["failures"]:
        L += ["", "## Validity failures / red flags", ""] + [f"- {x}" for x in g["G1"]["failures"] + g["red_flags"]]
    (D / f"REPORT_{level}.md").write_text("\n".join(L) + "\n")
    print(verdict, {k: g[k]["pass_"] for k in ("G1", "G2", "G3", "G4")}, "red", len(g["red_flags"]),
          "tests pass", sum(v is True for v in t.values()), "/", sum(not isinstance(v, str) for v in t.values()))


if __name__ == "__main__":
    main(*sys.argv[1:])

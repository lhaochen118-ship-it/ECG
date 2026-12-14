"""B1 + B2 analysis. python analyse_b.py {b1,b2}"""
import json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2]))
from research_v2.lib.report import md_table, write_verdict
STRESS = ["t3", "contam", "corr"]; REG = ["gauss"] + STRESS


def load(p):
    return [json.loads(l) for l in open(p)] if Path(p).exists() else []


def table(rows):
    by = defaultdict(dict)
    for r in rows:
        if r["status"] == "ROW": by[tuple(r["unit"][:4])][r["unit"][4]] = r
    return by


def gm_ratio(by, a, b, reg):
    v = [np.log(c[a]["mse"] / c[b]["mse"]) for k, c in by.items() if k[0] == reg and a in c and b in c
         and np.isfinite(c[a]["mse"]) and np.isfinite(c[b]["mse"])]
    if len(v) < 2: return None, None, len(v)
    m, se = np.mean(v), np.std(v, ddof=1) / np.sqrt(len(v))
    return float(np.exp(m)), (float(np.exp(m - 2.2 * se)), float(np.exp(m + 2.2 * se))), len(v)   # t_{11,.975} ~ 2.2


def summary_rows(rows, arms):
    out = []
    for reg in REG:
        for a in arms:
            rr = [r for r in rows if r["unit"][0] == reg and r["unit"][4] == a]
            ok = [r for r in rr if r["status"] == "ROW"]
            out.append([reg, a, len(ok), len(rr) - len(ok), sum(r.get("divergent", False) for r in ok),
                        f"{np.exp(np.mean([np.log(r['mse']) for r in ok if np.isfinite(r['mse'])])):.4f}" if ok else "-",
                        f"{np.mean([r['capture'] for r in ok if 'capture' in r]):.3f}" if any('capture' in r for r in ok) else "-",
                        f"{np.mean([r['fit_s'] for r in ok]):.1f}" if ok else "-",
                        f"{max(r['maxrss_mb'] for r in rr):.0f}" if rr else "-"])
    return out


def b1():
    rows = load(HERE / "raw/b1.jsonl"); by = table(rows); res = {}
    for v in ["R1", "R2", "R3", "R4"]:
        fails = sum(r["status"] != "ROW" or r.get("divergent") for r in rows if r["unit"][4] == v)
        rat = {reg: gm_ratio(by, v, "R0", reg) for reg in REG}
        nst = sum(1 for reg in STRESS if rat[reg][0] is not None and rat[reg][0] <= .90)
        ok = fails == 0 and nst >= 2 and rat["gauss"][0] is not None and rat["gauss"][0] <= 1.05
        res[v] = dict(failures_or_divergent=fails, ratio_vs_R0={k: v_[0] for k, v_ in rat.items()},
                      ci={k: v_[1] for k, v_ in rat.items()}, n_stress_pass=nst, passes=ok,
                      mean_stress_ratio=float(np.mean([rat[s][0] for s in STRESS if rat[s][0] is not None])))
    r0_div = sum(r["status"] != "ROW" or r.get("divergent") for r in rows if r["unit"][4] == "R0")
    passing = sorted([v for v in res if res[v]["passes"]], key=lambda v: (-res[v]["n_stress_pass"], res[v]["mean_stress_ratio"]))
    verdict = "PASS" if passing else "FAIL"
    md = ["# B1-ROBUST-SMOKE S1 tables", "", md_table(["regime", "arm", "ok", "failed", "divergent", "geo-mean MSE", "capture", "fit s", "max RSS MB"],
          summary_rows(rows, ["R0", "R1", "R2", "R3", "R4"])), "", f"R0 failures/divergences: {r0_div}", "",
          "Paired geometric-mean MSE ratio vs R0 (approx. 95% CI):", "",
          md_table(["variant"] + REG + ["stress passed", "passes"], [[v] + [f"{res[v]['ratio_vs_R0'][g]:.3f} {tuple(round(c, 3) for c in res[v]['ci'][g]) if res[v]['ci'][g] else ''}" for g in REG]
                                                                     + [res[v]["n_stress_pass"], res[v]["passes"]] for v in res]),
          "", f"Advancing (top 2): {passing[:2]}", "", f"**Verdict: {verdict}**"]
    (HERE / "B1_TABLES.md").write_text("\n".join(md) + "\n")
    write_verdict(HERE / "verdict.json", "B1-ROBUST-SMOKE", verdict, stage="S1", per_variant=res, advancing=passing[:2], r0_failures=r0_div)
    print(verdict, passing, json.dumps({v: (res[v]["ratio_vs_R0"], res[v]["failures_or_divergent"]) for v in res}))


def b2():
    D2 = HERE.parent / "B2-STRONG-SDR-BASELINES"
    rows = load(HERE / "raw/b1.jsonl") + load(D2 / "raw/b2.jsonl"); by = table(rows)
    v1 = json.load(open(HERE / "verdict.json"))
    m1arms = ["R0"] + list(v1.get("advancing", []))
    base = ["MAVE", "RMAVE", "SMAVE", "MLP-OPG", "LGB"]; res = {}
    def gmean(reg, a):
        v = [np.log(c[a]["mse"]) for k, c in by.items() if k[0] == reg and a in c and np.isfinite(c[a]["mse"])]
        return float(np.exp(np.mean(v))) if v else np.inf
    win = []
    for reg in REG:
        bm = min(m1arms, key=lambda a: gmean(reg, a)); bb = min(base, key=lambda a: gmean(reg, a))
        rat, ci, n = gm_ratio(by, bm, bb, reg)
        ts = [np.mean([c[a]["fit_s"] for k, c in by.items() if k[0] == reg and a in c]) for a in (bm, bb)]
        res[reg] = dict(best_m1=bm, best_baseline=bb, ratio=rat, ci=ci, n=n, time_m1=ts[0], time_base=ts[1])
        if reg in STRESS and ci is not None and ci[1] < 1: win.append(reg)
    verdict = "PASS" if win else "FAIL"
    md = ["# B2-STRONG-SDR-BASELINES S1 tables", "", md_table(["regime", "arm", "ok", "failed", "divergent", "geo-mean MSE", "capture", "fit s", "max RSS MB"],
          summary_rows(rows, m1arms + base)), "", "Best M1 arm vs best baseline per regime (MSE ratio, approx. 95% CI):", "",
          md_table(["regime", "best M1", "best baseline", "ratio", "CI", "fit s M1", "fit s base"],
                   [[g, res[g]["best_m1"], res[g]["best_baseline"], None if res[g]["ratio"] is None else round(res[g]["ratio"], 3), res[g]["ci"],
                     round(res[g]["time_m1"], 1), round(res[g]["time_base"], 1)] for g in REG]),
          "", f"Stress regimes with a significant M1 advantage: {win}", "", f"**Verdict: {verdict}**"]
    (D2 / "B2_TABLES.md").write_text("\n".join(md) + "\n")
    write_verdict(D2 / "verdict.json", "B2-STRONG-SDR-BASELINES", verdict, stage="S1", per_regime=res, wins=win)
    print(verdict, json.dumps(res, default=str))


if __name__ == "__main__":
    {"b1": b1, "b2": b2}[sys.argv[1]]()

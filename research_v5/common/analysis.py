"""Pre-registered W2 analyses (written before any full result). Each job's analysis.py calls analyse(job, level).

Conventions: rates report raw k/n; false-certificate / false-safe rates use the one-sided exact CP 95% upper bound,
coverage the one-sided exact CP 95% lower bound. Failed units are counted against the gate (as a false certificate /
non-coverage); they are also listed explicitly. Gates are evaluated at level 'full' only; smoke/screening produce
the same tables with verdict 'SCREEN' (code/red-flag check, not a scientific result).
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from research_v5.common.core import ROOT, cp_lower, cp_upper

RES = ROOT / "research_v5" / "results"
GATE_FC = 0.06            # alpha + .01 (E: alpha=.05; P: alpha=.05)
GATE_S_FC = 0.06          # alpha + delta + .01 = .025 + .025 + .01
GATE_S_COV = 0.965        # 1 - delta - .01


def load(job, level):
    d = RES / job / "raw" / level
    rows = []
    for p in sorted(d.glob("*.jsonl")):
        rows += [json.loads(l) for l in open(p)]
    return rows


def _rate(k, n):
    return dict(k=int(k), n=int(n), rate=(k / n if n else None), cp_upper=cp_upper(k, n), cp_lower=cp_lower(k, n))


def _med(x):
    x = [v for v in x if v is not None]
    return float(np.median(x)) if x else None


def _group(rows, *keys):
    g = defaultdict(list)
    for r in rows:
        g[tuple(r.get(k) for k in keys)].append(r)
    return g


def failures(rows):
    return [dict(test_id=r.get("test_id"), design_id=r.get("design_id"), replicate_id=r.get("replicate_id"),
                 reason=r.get("failure_reason")) for r in rows if r.get("status") != "ok"]


# ---------------------------------------------------------------------------------------------- E1-DIRECT
def e1_direct(rows, full):
    out, verdict = {}, {}
    for (t, d), rs in sorted(_group(rows, "test_id", "design_id").items()):
        n = len(rs)
        bad = sum(r.get("status") != "ok" for r in rs)
        ok = [r for r in rs if r.get("status") == "ok"]
        k = sum(bool(r["crossed"]) for r in ok)
        s = dict(design=d, failed=bad, crossing=_rate(k + bad, n))
        if t == "E1-10":
            s["power"] = _rate(k, len(ok))
            s["median_stop_n_if_crossed"] = _med([r["n_used"] for r in ok if r["crossed"]])
            verdict[f"{t}|{d}"] = "REPORTED" if full else "SCREEN"
        else:
            if t == "E1-09":
                per = defaultdict(lambda: [0, 0])
                for r in ok:
                    for j, c in enumerate(r["per_checkpoint_crossed"]):
                        per[j][0] += int(c)
                        per[j][1] += 1
                s["per_checkpoint_index"] = {j: _rate(a, b) for j, (a, b) in sorted(per.items())}
                s["level_sum_max"] = max(r["level_per_checkpoint"] * r["n_checkpoints"] for r in ok) if ok else None
            g = s["crossing"]["cp_upper"] <= GATE_FC
            verdict[t] = ("PASS" if g else "FAIL") if full else "SCREEN"
        out[f"{t}|{d}"] = s
    return out, verdict


# ---------------------------------------------------------------------------------------------- E end-to-end
def _e_row_stats(rs, expected=None):
    ok = [r for r in rs if r.get("status") == "ok"]
    bad = len(rs) - len(ok)
    cert = [r for r in ok if r["certified"]]
    harm = [r for r in cert if r["T_huber_gain"] < 0]
    fcert = [r for r in cert if r["T_huber_gain"] <= 0]
    s = dict(n=len(rs), failed=bad, fail_closed=sum(not r["crb_status"].startswith("ok") for r in ok),
             certified=_rate(len(cert), len(ok)), abstain_rate=(1 - len(cert) / len(ok)) if ok else None,
             false_cert_gain_le0=_rate(len(fcert) + bad, len(rs)), harmful_cert=_rate(len(harm) + bad, len(rs)),
             median_T_huber_gain=_med([r["T_huber_gain"] for r in ok]),
             median_T_huber_gain_rel=_med([r["T_huber_gain_rel"] for r in ok]),
             mean_T_huber_gain_rel=float(np.mean([r["T_huber_gain_rel"] for r in ok])) if ok else None,
             median_uncert_gain_rel=_med([r["T_huber_gain_uncert_rel"] for r in ok]),
             median_rmse_ratio=_med([r["T_rmse_patch"] / r["T_rmse_F"] for r in ok]),
             median_selected_checkpoint=_med([r["selected_checkpoint"] for r in ok]),
             median_path_len=_med([r["path_len"] for r in ok]),
             median_runtime_s=_med([r["runtime_s"] for r in ok]),
             max_peak_mb=max([r.get("peak_memory_mb") or 0 for r in ok], default=None),
             median_V_used_selected=_med([next((c["n_used"] for c in r["cert_rows"] if c["c"] ==
                                                r["selected_checkpoint"]), None) for r in cert]))
    if expected is not None and expected[0] is not None:
        kind, feats = expected
        def rec(r):
            if not r["selected_specs"]:
                return False
            sp = r["selected_specs"][0]
            if not sp.startswith(kind):
                return False
            if feats:
                inside = sp[sp.find("(") + 1:sp.find(")")].split(",")
                return sorted(int(x) for x in inside) == sorted(feats)
            return True
        s["recovery_first_step"] = _rate(sum(rec(r) for r in cert), len(ok))
    return s


def e1_e2e(rows, full):
    out, verdict = {}, {}
    for (t, d), rs in sorted(_group(rows, "test_id", "design_id").items()):
        out[f"{t}|{d}"] = _e_row_stats(rs)
    for t in ("E1-06", "E1-07"):
        rs = [r for r in rows if r.get("test_id") == t]
        if not rs:
            continue
        ok = [r for r in rs if r.get("status") == "ok"]
        bad = len(rs) - len(ok)
        if t == "E1-06":      # false certificate = certified patch whose population (T, n=50k) gain <= 0
            k = sum(r["certified"] and r["T_huber_gain"] <= 0 for r in ok) + bad
        else:                 # oracle F is Huber-optimal under symmetric noise: every certificate is false
            k = sum(r["certified"] for r in ok) + bad
        out[f"{t}|pooled"] = dict(false_cert=_rate(k, len(rs)), failed=bad,
                                  any_cert=_rate(sum(r["certified"] for r in ok), len(ok)))
        verdict[t] = ("PASS" if cp_upper(k, len(rs)) <= GATE_FC else "FAIL") if full else "SCREEN"
    return out, verdict


E2_EXPECT = {"E2-01": ("CONST", ()), "E2-02": ("LIN", ()), "E2-03": ("SHAPE", (5,)), "E2-04": ("PAIR", (4, 5)),
             "E2-05": ("SHAPE", (6,)), "E2-06": (None, ()), "E2-07": (None, ()), "E2-08": (None, ()),
             "E2-09": ("LIN", ())}


def e2(rows, full):
    out, verdict = {}, {}
    for (t, d), rs in sorted(_group(rows, "test_id", "design_id").items()):
        out[f"{t}|{d}"] = _e_row_stats(rs, E2_EXPECT.get(t))
    core = ["E2-01", "E2-02", "E2-03", "E2-04"]
    key = "moderate|n=2000"
    passing = [t for t in core if f"{t}|{key}" in out and (out[f"{t}|{key}"]["median_T_huber_gain"] or 0) > 0]
    rel = [out[f"{t}|{key}"]["median_T_huber_gain_rel"] for t in passing]
    med_rel = float(np.median(rel)) if rel else None
    neg_ok = all(out[f"{t}|{d}"]["harmful_cert"]["cp_upper"] <= GATE_FC
                 for t in ("E2-06", "E2-07") for d in ([f"moderate|n=2000"] if t == "E2-06" else ["none|n=2000"])
                 if f"{t}|{d}" in out)
    gate = dict(core_passing=passing, n_core_passing=len(passing), median_rel_gain_passing=med_rel,
                negative_controls_harmful_ok=neg_ok,
                rule=">=3/4 core (E2-01..04, moderate, n=2000) median certified T Huber gain > 0; median of their "
                     "median relative gains >= .05; E2-06 (moderate) / E2-07 harmful-cert CP-upper <= .06 at n=2000")
    out["E2_gate"] = gate
    g = len(passing) >= 3 and med_rel is not None and med_rel >= 0.05 and neg_ok
    verdict["E2-01..04 gate"] = ("PASS" if g else "FAIL") if full else "SCREEN"
    for t in core:
        verdict[t] = ("PASS" if t in passing else "FAIL") if full else "SCREEN"
    for t in ("E2-05", "E2-08", "E2-09"):
        verdict[t] = "REPORTED" if full else "SCREEN"
    for t in ("E2-06", "E2-07"):
        verdict[t] = ("PASS" if neg_ok else "FAIL") if full else "SCREEN"
    return out, verdict


# ---------------------------------------------------------------------------------------------- P1
POL = ("adaptive_bottleneck", "uniform", "active_round_robin")


def p1(rows, full):
    out, verdict = {}, {}
    gate_null, gate_pow, gate_lab, pilot_ok = True, True, [], True
    for (t, d), rs in sorted(_group(rows, "test_id", "design_id").items()):
        ok = [r for r in rs if r.get("status") == "ok"]
        bad = len(rs) - len(ok)
        null = ok[0]["null_true"] if ok else None
        s = dict(n=len(rs), failed=bad, null_true=null, global_mean=ok[0]["global_mean"] if ok else None,
                 worst_group_mean=ok[0]["worst_group_mean"] if ok else None)
        for p in POL:
            acc = sum(r[p]["accept"] for r in ok)
            s[p] = dict(accept=_rate(acc + (bad if null else 0), len(rs)),
                        median_total_labels=_med([r[p]["total_labels"] for r in ok]),
                        median_group_labels=_med([r[p]["group_labels"] for r in ok]),
                        median_screen_cost=_med([r[p]["screen_cost"] for r in ok]),
                        min_group_labels=min([r[p]["min_group_labels"] for r in ok], default=None),
                        pilot_first_all=all(r[p]["pilot_first"] for r in ok))
            pilot_ok &= s[p]["pilot_first_all"] and (s[p]["min_group_labels"] or 0) >= 20
        if ok:
            sav = [(r["uniform"]["total_labels"] - r["adaptive_bottleneck"]["total_labels"]) / r["uniform"]["total_labels"]
                   for r in ok]
            s["median_rel_saving_adaptive_vs_uniform"] = _med(sav)
            s["median_rel_saving_adaptive_vs_active_rr"] = _med(
                [(r["active_round_robin"]["total_labels"] - r["adaptive_bottleneck"]["total_labels"]) /
                 r["active_round_robin"]["total_labels"] for r in ok])
            s["power_loss_adaptive_vs_uniform"] = (s["uniform"]["accept"]["rate"] - s["adaptive_bottleneck"]["accept"]["rate"])
        out[f"{t}|{d}"] = s
        if null and t != "P1-10":
            for p in POL:
                gate_null &= s[p]["accept"]["cp_upper"] <= GATE_FC
        if t == "P1-01":
            for p in ("adaptive_bottleneck", "uniform"):
                gate_pow &= (s[p]["accept"]["rate"] or 0) >= 0.80
        if t == "P1-08" and not null:
            gate_lab.append((s["median_rel_saving_adaptive_vs_uniform"] or 0) >= 0.20 and
                            (s["power_loss_adaptive_vs_uniform"] or 0) <= 0.05)
    lab = bool(gate_lab) and all(gate_lab)
    out["P1_gate"] = dict(false_safe_all_nulls=gate_null, power_P1_01=gate_pow, adaptive_labels=lab,
                          adaptive_per_design=gate_lab, pilot=pilot_ok)
    f = lambda c: ("PASS" if c else "FAIL") if full else "SCREEN"
    for t in ("P1-02", "P1-03", "P1-04", "P1-05", "P1-06", "P1-07"):
        verdict[t] = f(all(out[k][p]["accept"]["cp_upper"] <= GATE_FC for k in out if k.startswith(t)
                           and out[k].get("null_true") for p in POL))
    verdict["P1-01"] = f(gate_pow)
    verdict["P1-08"] = f(lab)
    verdict["P1-09"] = f(pilot_ok)
    verdict["P1-10"] = "REPORTED" if full else "SCREEN"
    verdict["P1 gate"] = f(gate_null and gate_pow and lab and pilot_ok)
    if full and gate_null and gate_pow and pilot_ok and not lab:
        verdict["P1 gate"] = "PASS_UNIFORM_ONLY (adaptive novelty not claimed; P1-08 failed)"
    return out, verdict


# ---------------------------------------------------------------------------------------------- S1
def s1(rows, full):
    out, verdict = {}, {}
    cov_ok, fc_ok, alts = True, True, []
    s10_ok = True
    for (t, d), rs in sorted(_group(rows, "test_id", "design_id").items()):
        ok = [r for r in rs if r.get("status") == "ok"]
        bad = len(rs) - len(ok)
        null = ok[0]["null_true"] if ok else None
        nonab = [r for r in ok if r["robust_status"] != "ABSTAIN_UNBOUNDED_RATIO"]
        covk = sum(bool(r["covered"]) for r in nonab)
        rc = sum(r["robust_cert"] for r in ok)
        s = dict(n=len(rs), failed=bad, null_true=null, target_gain_true=ok[0]["target_gain_true"] if ok else None,
                 source_gain_true=ok[0]["source_gain_true"] if ok else None, w_true_max=ok[0]["w_true_max"] if ok else None,
                 abstain=_rate(len(ok) - len(nonab), len(ok)), coverage=_rate(covk, len(nonab) + bad),
                 median_w_max=_med([r["w_max"] for r in nonab]),
                 robust_cert=_rate(rc + (bad if null else 0), len(rs)),
                 unweighted_cert=_rate(sum(r["unweighted_cert"] for r in ok), len(ok)),
                 plugin_cert=_rate(sum(bool(r["plugin_cert"]) for r in ok), len(ok)),
                 plugin_undefined=sum(r["plugin_cert"] is None for r in ok),
                 oracle_cert=_rate(sum(r["oracle_cert"] for r in ok), len(ok)),
                 mean_target_test_gain=float(np.mean([r["target_test_gain"] for r in ok])) if ok else None,
                 median_robust_n_used_if_cert=_med([r["robust_n_used"] for r in ok if r["robust_cert"]]))
        out[f"{t}|{d}"] = s
        core = ok and ok[0]["kind"] == "core"
        if core:
            cov_ok &= (s["coverage"]["cp_lower"] or 0) >= GATE_S_COV
            if null:
                fc_ok &= s["robust_cert"]["cp_upper"] <= GATE_S_FC
            else:
                alts.append((t, d, s["robust_cert"]["rate"], s["oracle_cert"]["rate"]))
        if t == "S1-10":
            s10_ok &= all((r["robust_status"] == "ABSTAIN_UNBOUNDED_RATIO") == (r["min_src_count"] == 0) for r in ok)
            s10_ok &= all(r["w_max"] is None or np.isfinite(r["w_max"]) for r in ok)
    ratios = {d.split("|")[1] for (t, d, pw, po) in alts if pw >= 0.5 and d.split("|")[1] != "r1"}  # true shifts only
    power_ok = len(ratios) >= 2
    not_dom = any(po and pw >= 0.5 * po for (_, _, pw, po) in alts)
    out["S1_gate"] = dict(coverage=cov_ok, false_cert=fc_ok, power_two_shifts=power_ok, shifts_with_power=sorted(ratios),
                          not_dominated_by_oracle=not_dom, s1_10_abstain_rule=s10_ok)
    f = lambda c: ("PASS" if c else "FAIL") if full else "SCREEN"
    for t in ("S1-01", "S1-02", "S1-03", "S1-04", "S1-06"):
        verdict[t] = f(all((out[k]["coverage"]["cp_lower"] or 0) >= GATE_S_COV and
                           out[k]["robust_cert"]["cp_upper"] <= GATE_S_FC for k in out if k.startswith(t)))
    verdict["S1-05"] = f(power_ok)
    verdict["S1-07"] = f(not_dom)
    verdict["S1-08"] = "REPORTED" if full else "SCREEN"
    verdict["S1-09"] = "REPORTED" if full else "SCREEN"
    verdict["S1-10"] = f(s10_ok)
    verdict["S1 gate"] = f(cov_ok and fc_ok and power_ok and not_dom and s10_ok)
    return out, verdict


FUN = {"E1-DIRECT": e1_direct, "E1-E2E": e1_e2e, "E2-CONTROLS": e2, "P1-SIM": p1, "S1-SIM": s1}


def analyse(job, level="full"):
    rows = load(job, level)
    summary, verdict = FUN[job](rows, level == "full")
    fails = failures(rows)
    summary = dict(job=job, level=level, n_rows=len(rows), n_failed=len(fails), failures=fails[:200], tables=summary)
    d = RES / job
    sfx = "" if level == "full" else f"_{level}"
    (d / f"summary{sfx}.json").write_text(json.dumps(summary, indent=1, default=float))
    (d / f"verdict{sfx}.json").write_text(json.dumps(dict(job=job, level=level, verdict=verdict), indent=1))
    return summary, verdict

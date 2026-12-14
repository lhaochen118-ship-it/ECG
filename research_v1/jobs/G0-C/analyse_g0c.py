"""G0-C analysis: dataset-level baseline table, ranks, resources, coverage of G0-C-01..06, cross-machine check.
Usage: python analyse_g0c.py <kaggle_out_dir> [<local_cpu_rows.jsonl>]"""
import csv, json, sys, collections, statistics as st
from pathlib import Path
HERE = Path(__file__).parent
out = Path(sys.argv[1]); local = Path(sys.argv[2]) if len(sys.argv) > 2 else None
man = {r["slug"]: r for r in csv.DictReader(open(HERE.parent / "G0-D/dataset_manifest.csv")) if r["partition"] == "screen"}
rows = [json.loads(l) for f in ("cpu/rows.jsonl", "gpu/rows.jsonl") for l in open(out / f)]
MODELS = ["egc", "egc_refit", "memory", "tabicl", "tabpfn35", "catboost", "lightgbm", "xgboost", "realmlp"]
ok = [r for r in rows if r["status"] == "ROW"]
cell = collections.defaultdict(list)
for r in ok: cell[(r["dataset_id"], r["model_name"])].append(r["primary_value"])
lines = ["# G0-C baseline panel (screen partition, 23 tasks x 3 seeds)\n",
         f"Source: Kaggle RTX PRO 6000 run (e10, v2); {len(rows)} rows, {len(ok)} ROW. "
         "Primary metric per task (lower is better: logloss / rmse / mae); mean over 3 seeds.\n",
         "| task | regime | metric | " + " | ".join(MODELS) + " |", "|" + "---|" * (3 + len(MODELS))]
ranks = collections.defaultdict(list); wins = collections.Counter()
BASE = [m for m in MODELS if m not in ("egc_refit",)]
for slug, mr in man.items():
    v = {m: st.mean(cell[(slug, m)]) for m in MODELS if len(cell[(slug, m)]) == 3}
    lines.append(f"| {slug} | {mr['regime']} | {mr['primary_metric']} | " +
                 " | ".join(f"{v[m]:.4g}" if m in v else "n/a" for m in MODELS) + " |")
    full = {m: v[m] for m in BASE if m in v and m not in ("egc", "memory")}  # common set: all tasks
    srt = sorted(full, key=full.get)
    for i, m in enumerate(srt): ranks[m].append(i + 1)
    if srt: wins[srt[0]] += 1
lines += ["\n## Mean rank over 23 tasks (models available on all tasks; 1 = best)\n", "| model | mean rank | wins |", "|---|---|---|"]
for m in sorted(ranks, key=lambda m: st.mean(ranks[m])):
    lines.append(f"| {m} | {st.mean(ranks[m]):.2f} | {wins[m]} |")
# EGC vs best tuned baseline and vs memory, on tasks where egc ran
lines += ["\n## EGC on its envelope (n_train capped 2,000, d<=300)\n", "| task | egc | egc_refit | memory | best other | best other model |", "|---|---|---|---|---|---|"]
for slug in man:
    if len(cell[(slug, "egc")]) == 3:
        oth = {m: st.mean(cell[(slug, m)]) for m in ("tabicl", "tabpfn35", "catboost", "lightgbm", "xgboost", "realmlp") if len(cell[(slug, m)]) == 3}
        b = min(oth, key=oth.get)
        lines.append(f"| {slug} | {st.mean(cell[(slug,'egc')]):.4g} | {st.mean(cell[(slug,'egc_refit')]) if len(cell[(slug,'egc_refit')])==3 else float('nan'):.4g} | "
                     f"{st.mean(cell[(slug,'memory')]):.4g} | {oth[b]:.4g} | {b} |")
# not-run / failures
lines += ["\n## Not run / failures (not silently dropped)\n", "| model | task | seed | status | reason |", "|---|---|---|---|---|"]
for r in rows:
    if r["status"] != "ROW":
        lines.append(f"| {r['model_name']} | {r['dataset_id']} | {r['seed']} | {r['status']} | {(r.get('error') or r.get('notes') or '')[:120]} |")
# resources (G0-C-06)
lines += ["\n## Resources (G0-C-06), median / max over 69 units\n", "| model | fit s med | fit s max | predict s med | peak RAM MB max | peak VRAM MB max |", "|---|---|---|---|---|---|"]
for m in MODELS:
    R = [r for r in ok if r["model_name"] == m]
    if not R: continue
    f = [r["runtime_fit_s"] or 0 for r in R]; p = [r["runtime_predict_s"] or 0 for r in R]
    lines.append(f"| {m} | {st.median(f):.1f} | {max(f):.1f} | {st.median(p):.2f} | {max(r['peak_ram_mb'] or 0 for r in R):.0f} | {max(r['peak_vram_mb'] or 0 for r in R):.0f} |")
# coverage
cov = collections.Counter()
for s, r in man.items():
    if r["split_rule"] == "iid": cov["iid_" + ("reg" if r["task_type"] == "regression" else "clf")] += 1
    if r["split_rule"] == "group": cov["group"] += 1
    if r["split_rule"] == "temporal": cov["temporal"] += 1
    if int(r["n_features"]) >= 100: cov["highdim"] += 1
    if float(r["missing_fraction"]) > 0 and int(r["n_categorical"]) > 0 and int(r["n_categorical"]) < int(r["n_features"]): cov["mixed_missing"] += 1
lines += ["\n## Coverage of G0-C tests\n", f"{dict(cov)}"]
# cross-machine check
if local and local.exists():
    loc = {(r["dataset_id"], r["model_name"], r["seed"]): r["primary_value"] for r in map(json.loads, open(local)) if r["status"] == "ROW"}
    d = [(k, abs(loc[k] - r["primary_value"]) / max(1e-12, abs(r["primary_value"]))) for r in ok
         for k in [(r["dataset_id"], r["model_name"], r["seed"])] if k in loc]
    by = collections.defaultdict(list)
    for k, x in d: by[k[1]].append(x)
    lines += ["\n## Cross-machine check (local 4-vCPU vs Kaggle), relative |diff| of primary metric\n", "| model | n | median | max |", "|---|---|---|---|"]
    for m, x in sorted(by.items()):
        lines.append(f"| {m} | {len(x)} | {st.median(x):.2e} | {max(x):.2e} |")
(HERE / "G0C_TABLES.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))

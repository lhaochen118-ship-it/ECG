"""G0-C — baseline refresh runner (runbook §2 G0-C). One unit = (task slug, model, repeat); each unit runs in a fresh
child process (peak RAM per unit). Rows -> <out>/rows.jsonl (RESULT_SCHEMA + metrics), predictions ->
<out>/preds/<slug>/<model>_r<k>.npz. Resumable (finished units are skipped).

  python research_v1/jobs/G0-C/run_g0c.py --tasks a,b --models catboost,lightgbm --workers 2 [--out DIR]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import traceback
from multiprocessing import get_context
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))


def run_unit(u):
    import numpy as np
    from research_v1.lib import metrics, models, prov, tasks
    slug, name, rep, out = u["slug"], u["model"], u["rep"], Path(u["out"])
    t_all = time.time()
    rows = None
    try:
        X, y, meta = tasks.load(slug)
        task = meta["task_type"]
        sp = [s for s in tasks.splits(meta, y) if s[0] == rep][0]
        _, tr, te = sp
        ncls = int(len(np.unique(y))) if task != "regression" else 0
        m = models.make(name, task, seed=rep, n_classes=max(ncls, 2))
        try:
            import torch
            if torch.cuda.is_available():
                torch.cuda.reset_peak_memory_stats()
        except Exception:
            torch = None
        t0 = time.time()
        m.fit(X.iloc[tr], y[tr])
        fit_s = time.time() - t0
        t0 = time.time()
        if task == "regression":
            pred = np.asarray(m.predict(X.iloc[te]), float)
            met = metrics.regression(y[te], pred)
        else:
            pred = np.asarray(m.predict_proba(X.iloc[te]), float)
            met = metrics.classification(y[te], pred)
        pred_s = time.time() - t0
        extra_preds = {}
        if name == "egc":                       # refit predictor from the same fit (separate row, RC-12)
            if task == "regression":
                extra_preds["egc_refit"] = np.asarray(m.predict(X.iloc[te], refit=True), float)
            else:
                extra_preds["egc_refit"] = np.asarray(m.predict_proba(X.iloc[te], refit=True), float)
        vram = 0.0
        if torch is not None and torch.cuda.is_available():
            vram = torch.cuda.max_memory_allocated() / 2 ** 20
        pm = meta["primary_metric"]
        pdir = out / "preds" / slug
        pdir.mkdir(parents=True, exist_ok=True)
        raw_path = Path(os.environ.get("RV1_DATA_DIR", "")) / f"{slug}.parquet" if os.environ.get("RV1_DATA_DIR") \
            else Path(meta["raw_path"])
        dhash = meta.get("raw_sha256") or prov.sha256_file(raw_path)
        rows = []
        for nm, pr in [(name, pred)] + list(extra_preds.items()):
            if nm != name:
                met = metrics.regression(y[te], pr) if task == "regression" else metrics.classification(y[te], pr)
            np.savez_compressed(pdir / f"{nm}_r{rep}.npz", te=te, pred=pr, y=y[te])
            r = prov.base_row(
                "G0-C", "G0", f"G0-C:{meta.get('regime', '')}", "NA", status="ROW", model_name=nm,
                checkpoint_hash=m.info.get("checkpoint"), license_id=models.LICENSES[nm], dataset_id=slug,
                dataset_hash=dhash, split_hash=tasks.split_hash(tr, te), grouping_rule=meta["split_rule"], seed=rep,
                primary_metric=pm, primary_value=met[pm], runtime_fit_s=fit_s,
                runtime_predict_s=pred_s, peak_ram_mb=prov.peak_ram_mb(), peak_vram_mb=vram,
                artifact_uri=str((pdir / f"{nm}_r{rep}.npz").relative_to(out)),
                notes=json.dumps(dict(metrics=met, n_train=len(tr), n_test=len(te), train_cap=tasks.TRAIN_CAP,
                                      pred_per_1k_s=pred_s / max(len(te), 1) * 1000, info=m.info,
                                      device=os.environ.get("RV1_DEVICE", "cpu"))))
            r["metrics"] = met
            rows.append(r)
    except models.NotApplicable as e:
        rows = [dict(job_id="G0-C", dataset_id=slug, model_name=n2, seed=rep, status="NOT_RUN", error=str(e))
                for n2 in ([name, "egc_refit"] if name == "egc" else [name])]
    except Exception as e:
        rows = [dict(job_id="G0-C", dataset_id=slug, model_name=name, seed=rep, status="IMPLEMENTATION_FAILURE",
                     error=f"{type(e).__name__}: {str(e)[:400]}", traceback=traceback.format_exc()[-1500:])]
    for r in rows:
        r["wall_s"] = round(time.time() - t_all, 2)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--models", required=True)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--out", default=os.environ.get("RV1_OUT", str(ROOT / "research_v1/jobs/G0-C/raw/local")))
    ap.add_argument("--repeats", default="0,1,2")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows_f = out / "rows.jsonl"
    done = set()
    if rows_f.exists():
        for line in rows_f.read_text().splitlines():
            r = json.loads(line)
            if r.get("status") in ("ROW", "NOT_RUN"):
                done.add((r["dataset_id"], r["model_name"], r["seed"]))
    U = [dict(slug=s, model=m, rep=int(r), out=str(out)) for s in a.tasks.split(",") for m in a.models.split(",")
         for r in a.repeats.split(",") if (s, m, int(r)) not in done]
    print(f"G0-C: {len(U)} units ({len(done)} done) -> {out}", flush=True)
    ctx = get_context("spawn")
    with ctx.Pool(a.workers, maxtasksperchild=1) as pool, open(rows_f, "a") as f:
        for rs in pool.imap_unordered(run_unit, U):
            for r in rs:
                f.write(json.dumps(r, default=float) + "\n")
                f.flush()
                pv = r.get("primary_value")
                print(f"  {r['dataset_id']:<28} {r['model_name']:<10} r{r['seed']} {r['status']:<8} "
                      f"{'' if pv is None else round(pv, 4)} {r.get('error', '')[:120]} ({r['wall_s']}s)", flush=True)


if __name__ == "__main__":
    main()

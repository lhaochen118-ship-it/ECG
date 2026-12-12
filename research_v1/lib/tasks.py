"""Task loading and split rules for research_v1 (runbook §3.1). Reads research_v1/jobs/G0-D/dataset_manifest.csv.

Split rules (registered; never tuned on test):
  iid       3 repeats r = 0,1,2 of an 80/20 split (stratified for classification), seed 1000 + r
  group     3 repeats of a group-disjoint 80/20 split (no group on both sides), seed 2000 + r
  temporal  3 rolling origins: train = rows with time rank < q_r, test = next 10 % in time,
            q_r in {0.6, 0.7, 0.8}; never shuffled
Time order: `time_col` may list several columns (e.g. year;month;day): rows are ranked lexicographically; numeric
components stay as features, a raw timestamp column is used for ordering only.
Training rows are capped at TRAIN_CAP (seeded subsample of the train side, same for every model) so that every
model in a comparison sees identical rows; the cap is recorded in each result row.
"""
from __future__ import annotations

import csv
import hashlib
import os
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = Path(os.environ.get("RV1_MANIFEST", ROOT / "research_v1" / "jobs" / "G0-D" / "dataset_manifest.csv"))
TRAIN_CAP = 10_000
N_REPEATS = 3


def manifest(path=MANIFEST):
    with open(path) as f:
        return {r["slug"]: r for r in csv.DictReader(f)}


def _split_list(s):
    return [c for c in (s or "").split(";") if c]


def load(slug, man=None):
    """Return X (DataFrame, categoricals as 'category'), y (ndarray), meta (dict incl. groups/time arrays)."""
    man = man or manifest()
    m = man[slug]
    path = os.environ.get("RV1_DATA_DIR")
    raw = Path(path) / f"{slug}.parquet" if path else Path(m["raw_path"])
    df = pd.read_parquet(raw)
    tgt = m["target_col"]
    df = df[df[tgt].notna()].reset_index(drop=True)
    groups = None
    if m.get("group_col"):
        gc = _split_list(m["group_col"])
        groups = df[gc].astype(str).agg("|".join, axis=1).to_numpy()
    time_ = None
    tcols = _split_list(m.get("time_col"))
    if tcols:
        # order key: lexicographic over the listed columns (numeric where possible, else datetime, else string)
        keys = []
        for c in tcols:
            v = df[c]
            if pd.api.types.is_numeric_dtype(v):
                keys.append(v.to_numpy(float))
            else:
                num = pd.to_numeric(v, errors="coerce")
                if num.notna().mean() > 0.99:
                    keys.append(num.to_numpy(float))
                else:
                    dt = pd.to_datetime(v, errors="coerce")
                    keys.append(dt.astype("int64").to_numpy(float) if dt.notna().mean() > 0.99
                                else pd.Series(v.astype(str)).rank(method="dense").to_numpy(float))
        order = np.lexsort(keys[::-1])
        time_ = np.empty(len(df))
        time_[order] = np.arange(len(df))          # rank in time (ties broken by row order, recorded)
    drop = set(_split_list(m.get("drop_cols"))) | {tgt}
    if m.get("group_col"):
        drop |= set(_split_list(m["group_col"]))
    if len(tcols) == 1 and not pd.api.types.is_numeric_dtype(df[tcols[0]]):
        drop.add(tcols[0])                         # raw timestamp string/datetime: ordering only
    # numeric time components (year, month, hour, ...) stay as features: they are known at prediction time
    X = df[[c for c in df.columns if c not in drop]].copy()
    cats = set(_split_list(m.get("cat_cols")))
    for c in X.columns:
        if c in cats or not pd.api.types.is_numeric_dtype(X[c]) or pd.api.types.is_bool_dtype(X[c]):
            num = None if c in cats else pd.to_numeric(X[c], errors="coerce")
            if num is not None and num.notna().sum() == X[c].notna().sum():
                X[c] = num.astype(float)           # numbers stored as category/string (e.g. pbcseq day)
            else:
                X[c] = X[c].astype(str).where(X[c].notna(), np.nan).astype("category")
        else:
            X[c] = pd.to_numeric(X[c], errors="coerce").astype(float)
    task = m["task_type"]
    y = df[tgt]
    if task == "regression":
        y = pd.to_numeric(y, errors="coerce").to_numpy(float)
    elif task == "binary":
        pos = m.get("positive_class")
        ys = y.astype(str).to_numpy()
        if not pos:
            vals, cnt = np.unique(ys, return_counts=True)
            pos = vals[np.argmin(cnt)]
        y = (ys == str(pos)).astype(int)
    else:
        y = pd.Categorical(y.astype(str)).codes.astype(int)
    meta = dict(m, groups=groups, time=time_, n=len(y), d=X.shape[1])
    return X, y, meta


def splits(meta, y):
    """List of (repeat, train_idx, test_idx) following the task's registered split rule."""
    n = len(y)
    rule = meta["split_rule"]
    out = []
    for r in range(N_REPEATS):
        if rule == "iid":
            rng = np.random.default_rng(1000 + r)
            if meta["task_type"] != "regression":
                te = []
                for c in np.unique(y):
                    idx = np.where(y == c)[0]
                    rng.shuffle(idx)
                    te.append(idx[:max(1, int(round(0.2 * len(idx))))])
                te = np.sort(np.concatenate(te))
            else:
                te = np.sort(rng.permutation(n)[:int(round(0.2 * n))])
            tr = np.setdiff1d(np.arange(n), te)
        elif rule == "group":
            g = meta["groups"]
            ug = np.unique(g)
            rng = np.random.default_rng(2000 + r)
            ug = ug[rng.permutation(len(ug))]
            cnt = pd.Series(g).value_counts()
            cum = np.cumsum(cnt.loc[ug].to_numpy())
            k = int(np.searchsorted(cum, 0.2 * n)) + 1
            isTe = np.isin(g, ug[:k])
            te, tr = np.where(isTe)[0], np.where(~isTe)[0]
        elif rule == "temporal":
            order = np.argsort(meta["time"], kind="stable")
            q = (0.6, 0.7, 0.8)[r]
            a, b = int(q * n), int(min(1.0, q + 0.1) * n)
            tr, te = np.sort(order[:a]), np.sort(order[a:b])
        else:
            raise ValueError(rule)
        if len(tr) > TRAIN_CAP:
            rng = np.random.default_rng(3000 + r)
            if rule == "temporal":            # keep the most recent TRAIN_CAP rows (no future leakage either way)
                tr = np.sort(tr[np.argsort(meta["time"][tr], kind="stable")][-TRAIN_CAP:])
            else:
                tr = np.sort(rng.choice(tr, TRAIN_CAP, replace=False))
        out.append((r, tr, te))
    return out


def split_hash(tr, te):
    h = hashlib.sha256()
    h.update(np.asarray(tr, np.int64).tobytes())
    h.update(b"|")
    h.update(np.asarray(te, np.int64).tobytes())
    return h.hexdigest()

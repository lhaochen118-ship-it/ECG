"""TabArena subset for J2.1 (dev) / J3.2 (holdout): lists frozen in bench/frozen_lists.json (D-011).

Build once (internet):  python -m bench.tabarena build      Verify offline:  python -m bench.tabarena verify
Processing (same matrix for every method): OpenML default target; binary target -> 1 = minority class (ties:
last sorted level); nominal/string features -> ordinal codes over sorted levels (missing -> NaN), so d stays <= 200;
numeric unchanged (NaN kept). Arrays pinned by sha256 in bench/tabarena_manifest.json.
Files: ta_<name>.npz (X, y, names, cat = 1 for ordinal-coded columns), looked up like bench.datasets._find.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import re
import sys

import numpy as np

from bench.datasets import ROOT, _find, _sha

LISTS = os.path.join(ROOT, "bench", "frozen_lists.json")
MANIFEST = os.path.join(ROOT, "bench", "tabarena_manifest.json")


def fname(name):
    return "ta_" + re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_").lower() + ".npz"


def lists():
    d = json.load(open(LISTS))
    return d["dev"], d["holdout"]


def load(name, verify=True):
    """-> X, y, names, cat (bool mask), meta (task: regression | binary)."""
    man = json.load(open(MANIFEST))[name]
    path = _find(fname(name))
    if verify:
        got = _sha(path)
        assert got == man["npz_sha256"], f"{name}: sha256 mismatch"
    z = np.load(path, allow_pickle=False)
    return z["X"], z["y"], [str(s) for s in z["names"]], z["cat"].astype(bool), man


def build(only=None):
    import urllib.request

    import arff  # liac-arff
    dev, hold = lists()
    man = json.load(open(MANIFEST)) if os.path.exists(MANIFEST) else {}
    out_dir = os.path.join(ROOT, "assets", "data")
    os.makedirs(out_dir, exist_ok=True)
    for e in dev + hold:
        if only and e["name"] not in only:
            continue
        did = e["openml_data_id"]
        desc = json.load(urllib.request.urlopen(f"https://www.openml.org/api/v1/json/data/{did}", timeout=60))
        desc = desc["data_set_description"]
        raw = urllib.request.urlopen(f"https://api.openml.org/data/v1/download/{desc['file_id']}", timeout=300).read()
        md5 = hashlib.md5(raw).hexdigest()
        assert md5 == desc["md5_checksum"], f"{e['name']}: md5 mismatch"
        A = arff.loads(raw.decode("utf-8"))             # liac-arff (scipy cannot read STRING attributes)
        attrs = [a for a, _ in A["attributes"]]
        types = {a: t for a, t in A["attributes"]}
        D = list(zip(*A["data"])) if A["data"] else []
        col_of = {a: D[i] for i, a in enumerate(attrs)}
        target = desc["default_target_attribute"]
        drop = set()
        for key in ("ignore_attribute", "row_id_attribute"):
            v = desc.get(key)
            drop |= set(v if isinstance(v, list) else [v]) if v else set()
        dec = lambda col: np.array(["?" if v is None else str(v) for v in col])
        pos = None
        if e["task"] == "binary":
            lab = dec(col_of[target])
            levs = sorted(set(lab) - {"?"})
            assert len(levs) == 2, (e["name"], levs)
            cnt = {lv: int(np.sum(lab == lv)) for lv in levs}
            pos = min(levs[::-1], key=lambda lv: cnt[lv])
            y = np.where(lab == "?", np.nan, (lab == pos).astype(float))
        else:
            y = np.array([np.nan if v is None else float(v) for v in col_of[target]])
        keep = ~np.isnan(y)
        cols, names, cat = [], [], []
        for a in attrs:
            if a == target or a in drop:
                continue
            col = [v for v, k in zip(col_of[a], keep) if k]
            if isinstance(types[a], list) or str(types[a]).upper() == "STRING":
                vals = dec(col)
                levs = sorted(set(vals) - {"?"})
                code = {lv: i for i, lv in enumerate(levs)}
                cols.append(np.array([code.get(v, np.nan) for v in vals], dtype=float))
                cat.append(1)
            else:
                cols.append(np.array([np.nan if v is None else float(v) for v in col], dtype=float))
                cat.append(0)
            names.append(a)
        X, y = np.column_stack(cols), y[keep]
        path = os.path.join(out_dir, fname(e["name"]))
        np.savez_compressed(path, X=X, y=y, names=np.array(names), cat=np.array(cat, dtype=np.int8))
        man[e["name"]] = dict(openml_data_id=did, openml_task_id=e["openml_task_id"], openml_name=desc["name"],
                              openml_version=int(desc["version"]), target=target, task=e["task"],
                              positive_class=None if pos is None else str(pos),
                              pos_rate=None if pos is None else round(float(y.mean()), 4), dropped=sorted(drop),
                              arff_md5=md5, n=int(len(y)), d=int(X.shape[1]), n_cat=int(sum(cat)),
                              nan_features=int(np.isnan(X).any(0).sum()), npz_sha256=_sha(path),
                              licence=desc.get("licence"), file=fname(e["name"]))
        print(e["name"], {k: man[e["name"]][k] for k in ("task", "n", "d", "n_cat", "nan_features")}, flush=True)
        with open(MANIFEST, "w") as fh:
            json.dump(man, fh, indent=1, sort_keys=True)


def verify():
    dev, hold = lists()
    for e in dev + hold:
        X, y, _, cat, m = load(e["name"])
        assert X.shape == (m["n"], m["d"]) and len(y) == m["n"] and len(cat) == m["d"], e["name"]
    print("tabarena OK:", len(dev), "dev +", len(hold), "holdout")


if __name__ == "__main__":
    {"build": lambda: build(sys.argv[2:] or None), "verify": verify}[sys.argv[1]]()

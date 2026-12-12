"""Frozen real-data registry (plan §20.2): every dataset is pinned by OpenML id + ARFF md5 BEFORE any run,
and the processed arrays are pinned by sha256. Jobs only ever call load(name); nothing is downloaded inside a
Kaggle session (RTX sessions have no internet, QR-A03), the processed .npz files travel in the assets.

Build once (container with internet):  python -m bench.datasets build
Verify (anywhere, offline):             python -m bench.datasets verify

Processing (fixed, documented, identical for every method):
  * OpenML ignore_attribute / row_id_attribute columns are dropped (energy: cooling_load = 2nd target)
  * rows with a missing target are dropped; feature NaNs are kept (EGC/HGB handle NaN, ridge gets median impute)
  * nominal features -> one-hot (all levels, sorted), numeric features unchanged; target float64
  * california_housing is subsampled ONCE to 5000 rows with rng seed 2026 (plan §20.2), stored subsampled.
Choice of OpenML versions (D-002): the curated OpenML-CTR23 regression suite (study 353) versions; for
"wine-quality" CTR23 provides white_wine (n=4898), used as the plan's wine-quality set.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "bench", "datasets_manifest.json")

# name -> (openml_id, target, max_rows)
J15 = {
    "concrete": (44959, "strength", None),
    "airfoil": (44957, "sound_pressure", None),
    "energy_efficiency": (44960, "heating_load", None),
    "abalone": (44956, "rings", None),
    "wine_quality": (44971, "quality", None),
    "california_housing": (44977, "medianHouseValue", 5000),
}
# J2.6 (plan: "6 bộ phân loại nhị phân OpenML nhỏ (n <= 5 000), chọn trước"). Selection rule fixed before any
# EGC run (D-010): OpenML-CC18 binary tasks, n <= 5000, numeric features only, no missing values, spread over n.
# Target = OpenML default target; positive class (y=1) = minority class (ties: last sorted level).
J26 = {
    "wdbc": (1510, "Class", None),
    "blood_transfusion": (1464, "Class", None),
    "diabetes": (37, "class", None),
    "qsar_biodeg": (1494, "Class", None),
    "banknote": (1462, "Class", None),
    "spambase": (44, "class", None),
}
# J2.4 (plan: "4 bộ có cột miền ... chọn trước"). Rule fixed before any run (see experiments/jobs/J2_4.py): OpenML-CTR23
# regression sets whose schema has a nominal attribute whose levels are geographic areas (region / city / zip code);
# none is in J1.5/J2.6/TabArena. n > 10000 -> fixed subsample of 10000 rows (seed 2026). The domain attribute stays
# in the npz as its one-hot columns ("region=...", "city=...", "zipcode=..."); J2.4 reads the domain from them and
# drops them from the features.
J24 = {
    "cps88wages": (44984, "wage", 10000),
    "kings_county": (44989, "price", 10000),
    "brazilian_houses": (44990, "total", 10000),
    "health_insurance": (44993, "whrswk", 10000),
}
REGISTRY = {**J15, **J26, **J24}
SUBSAMPLE_SEED = 2026


def asset_root():
    """Processed arrays: $ECG_ASSETS/data (Kaggle: the mounted assets dataset) else <repo>/assets/data."""
    for cand in (os.environ.get("ECG_ASSETS"), os.path.join(ROOT, "assets")):
        if cand and os.path.isdir(os.path.join(cand, "data")):
            return os.path.join(cand, "data")
    raise FileNotFoundError("no assets/data directory (set ECG_ASSETS)")


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _find(fname):
    """First existing <root>/data/<fname> over $ECG_ASSETS, its subfolders (Kaggle mounts vary), <repo>/assets."""
    roots = [os.environ.get("ECG_ASSETS"), os.path.join(ROOT, "assets")]
    for r in roots:
        if r and os.path.exists(os.path.join(r, "data", fname)):
            return os.path.join(r, "data", fname)
        if r and os.path.exists(os.path.join(r, fname)):
            return os.path.join(r, fname)
    raise FileNotFoundError(fname)


def load(name, verify=True):
    """-> X (float64, n x d), y (float64), feature names (list), meta dict."""
    man = json.load(open(MANIFEST))[name]
    path = _find(f"{name}.npz")
    if verify:
        got = _sha(path)
        assert got == man["npz_sha256"], f"{name}: sha256 mismatch {got} != {man['npz_sha256']}"
    z = np.load(path, allow_pickle=False)
    return z["X"], z["y"], [str(s) for s in z["names"]], man


# ----------------------------------------------------------------------------- build (needs internet)
def _parse_arff(text):
    from scipy.io import arff
    data, meta = arff.loadarff(io.StringIO(text))
    return data, meta


def _process(data, meta, target, drop=()):
    cols, names = [], []
    pos = None
    if meta[target][0] == "nominal":          # binary classification: minority level -> 1
        lab = np.array([v.decode() if isinstance(v, bytes) else str(v) for v in data[target]])
        levs = sorted(set(lab) - {"?"})
        assert len(levs) == 2, f"{target}: expected 2 classes, got {levs}"
        cnt = {lv: int(np.sum(lab == lv)) for lv in levs}
        pos = min(levs[::-1], key=lambda lv: cnt[lv])
        y = np.where(lab == "?", np.nan, (lab == pos).astype(float))
    else:
        y = np.asarray(data[target], dtype=float)
    keep = ~np.isnan(y)
    for a in meta.names():
        if a == target or a in drop:          # OpenML ignore/row-id attributes (e.g. 2nd target cooling_load)
            continue
        typ = meta[a][0]
        col = data[a][keep]
        if typ == "nominal":
            vals = np.array([v.decode() if isinstance(v, bytes) else str(v) for v in col])
            for lev in sorted(set(vals) - {"?"}):
                cols.append((vals == lev).astype(float))
                names.append(f"{a}={lev}")
        else:
            cols.append(np.asarray(col, dtype=float))
            names.append(a)
    return np.column_stack(cols), y[keep], names, pos


def build(names=None):
    import urllib.request
    man = json.load(open(MANIFEST)) if os.path.exists(MANIFEST) else {}
    out_dir = os.path.join(ROOT, "assets", "data")
    os.makedirs(out_dir, exist_ok=True)
    for name, (did, target, max_rows) in REGISTRY.items():
        if names and name not in names:
            continue
        desc = json.load(urllib.request.urlopen(f"https://www.openml.org/api/v1/json/data/{did}", timeout=60))
        desc = desc["data_set_description"]
        raw = urllib.request.urlopen(f"https://api.openml.org/data/v1/download/{desc['file_id']}", timeout=120).read()
        md5 = hashlib.md5(raw).hexdigest()
        assert md5 == desc["md5_checksum"], f"{name}: ARFF md5 {md5} != OpenML {desc['md5_checksum']}"
        data, meta = _parse_arff(raw.decode("utf-8"))
        drop = set()
        for key in ("ignore_attribute", "row_id_attribute"):
            v = desc.get(key)
            drop |= set(v if isinstance(v, list) else [v]) if v else set()
        X, y, fnames, pos = _process(data, meta, target, drop)
        n_full = len(y)
        if max_rows and n_full > max_rows:
            idx = np.sort(np.random.default_rng(SUBSAMPLE_SEED).choice(n_full, max_rows, replace=False))
            X, y = X[idx], y[idx]
        path = os.path.join(out_dir, f"{name}.npz")
        np.savez_compressed(path, X=X, y=y, names=np.array(fnames))
        man[name] = dict(openml_id=did, openml_name=desc["name"], openml_version=int(desc["version"]),
                         target=target, dropped=sorted(drop), arff_md5=md5, n_full=n_full, n=int(len(y)), d=int(X.shape[1]),
                         subsample=dict(rows=max_rows, seed=SUBSAMPLE_SEED) if max_rows else None,
                         nan_features=int(np.isnan(X).any(0).sum()), npz_sha256=_sha(path),
                         licence=desc.get("licence"))
        if pos is not None:
            man[name].update(task="binary", positive_class=pos, pos_rate=round(float(y.mean()), 4))
        print(name, man[name])
    with open(MANIFEST, "w") as fh:
        json.dump(man, fh, indent=1, sort_keys=True)


def verify():
    man = json.load(open(MANIFEST))
    for name in man:
        X, y, _, m = load(name)
        assert X.shape == (m["n"], m["d"]) and len(y) == m["n"], name
    print("datasets OK:", ", ".join(man))


if __name__ == "__main__":
    {"build": lambda: build(sys.argv[2:] or None), "verify": verify}[sys.argv[1]]()

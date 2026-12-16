"""X4 confirmation tasks (OpenML CTR23 regression suite, untouched by V1-V7 development). Fetched once, sha256-pinned;
the cache directory is git-ignored. stabf (grid_stability) is a deterministic function of the target -> dropped."""
from __future__ import annotations

import hashlib
import urllib.request
from pathlib import Path

import pandas as pd

CACHE = Path(__file__).resolve().parent / "cache"
TASKS = {
    "superconductivity": dict(did=44964, target="critical_temp", drop=(),
                              sha="4b49f014079c0a7d9aa8d26cc1d483b788d82efdfc31e5532f5333c6a6c34058"),
    "physiochemical_protein": dict(did=44963, target="RMSD", drop=(),
                                   sha="8dec019ca95e818d0ba232a8a56da3e80e97df6d1e92984e8671ea18b3d8adee"),
    "grid_stability": dict(did=44973, target="stab", drop=("stabf",),
                           sha="b2880dc35533465b4145c374806f90b5e3856de4faf473e43adb069a6e39ec6b"),
    "cpu_activity": dict(did=44978, target="usr", drop=(),
                         sha="c5c039e21376bd6745c78f393cda20963e4d01af4f3c7f5a81f00ca6d4b89637"),
}


def path(slug):
    d = TASKS[slug]["did"]
    return CACHE / f"dataset_{d}.pq"


def fetch(slug):
    p = path(slug)
    if not p.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        d = TASKS[slug]["did"]
        urllib.request.urlretrieve(f"https://data.openml.org/datasets/{d // 10000:04d}/{d}/dataset_{d}.pq", p)
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    if h != TASKS[slug]["sha"]:
        raise RuntimeError(f"{slug}: sha256 mismatch {h}")
    return p


def load(slug):
    t = TASKS[slug]
    df = pd.read_parquet(fetch(slug))
    y = df[t["target"]].to_numpy(float)
    X = df.drop(columns=[t["target"], *t["drop"]])
    return X, y, {}

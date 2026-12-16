"""X6 — FRESH confirmation of the X5 clip variants (D-033 follow-up). Four OpenML CTR23 regression tasks never used in
V1-V7 (only listed in the V4-R0-DATA metadata scan): kin8nm (44980), pumadyn32nh (44981), naval_propulsion_plant
(44969), sarcos (44976). sha256-pinned parquet files; cache git-ignored.
Pre-registered drops (other targets / outputs, not available at prediction time):
  naval: gt_turbine_decay_state_coefficient (second target of the same plant simulation);
  sarcos: V23..V28 (other joint torques = other outputs; inputs are V1..V21).
Unit body = the locked X5 real unit (research_v7.experiments.x5_variants.real_unit) with the task loader replaced;
design IID, seeds 0..9, test_id X6-01 (fresh rng keys). Same selectors as X5 (probe variants not applicable)."""
from __future__ import annotations

import hashlib
import urllib.request
from pathlib import Path

import pandas as pd

import research_v7.experiments.x5_variants as X5

CACHE = Path(__file__).resolve().parents[1] / "data" / "cache"
TASKS = {
    "kin8nm": dict(did=44980, target="y", drop=(),
                   sha="f5a5a1ac2fba8ff5364671fa2cce2441220840166b81a54fc0bf37eded060a75"),
    "pumadyn32nh": dict(did=44981, target="thetadd6", drop=(),
                        sha="ff39ebf53234388cb50ced5ea6778e36c0bbed073b6c1e36ad1a657b11af5e11"),
    "naval_propulsion_plant": dict(did=44969, target="gt_compressor_decay_state_coefficient",
                                   drop=("gt_turbine_decay_state_coefficient",),
                                   sha="c6d54fc6df414bcdd05d1e37979c4ab0b9da46722a668323f81d675e2c4fe9d3"),
    "sarcos": dict(did=44976, target="V22", drop=("V23", "V24", "V25", "V26", "V27", "V28"),
                   sha="b49cde3b0190d948d0ebfa7ea1ab1bad9c00964c88d0bef56b7e01ddbf374fbf"),
}
SEEDS = {"smoke": 1, "full": 10}


def load(slug):
    t = TASKS[slug]
    p = CACHE / f"dataset_{t['did']}.pq"
    if not p.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(
            f"https://data.openml.org/datasets/{t['did'] // 10000:04d}/{t['did']}/dataset_{t['did']}.pq", p)
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    if h != t["sha"]:
        raise RuntimeError(f"{slug}: sha256 mismatch {h}")
    df = pd.read_parquet(p)
    y = df[t["target"]].to_numpy(float)
    X = df.drop(columns=[t["target"], *t["drop"]])
    return X, y, {}


def units(level):
    tasks = list(TASKS) if level == "full" else ["kin8nm"]
    return [dict(test_id="X6-01", kind="real", design="IID", task=t, seed=s, unit_id=f"IID|{t}|{s}", level=level,
                 cost={"sarcos": 4}.get(t, 1))
            for t in tasks for s in range(SEEDS[level])]


def unit(u):
    X5.load_task = load          # real_unit calls the module-level loader for test_ids other than X4-01
    return X5.unit(u)

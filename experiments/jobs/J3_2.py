"""J3.2 — preregistered confirmation on the 10 frozen TabArena HOLDOUT sets (gate G3). Same frozen code and
configuration as J2.1 (experiments/jobs/J2_1.py), run once; only the list differs (D-011)."""
from experiments.jobs import J2_1 as _J


def units(cfg):
    return _J.units(dict(cfg, list="holdout"))


def run(u):
    return _J.run(u)


def reduce(rows, cfg):
    return _J.reduce(rows, dict(cfg, list="holdout"))

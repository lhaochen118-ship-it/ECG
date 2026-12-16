"""X4 — confirmation on four untouched OpenML CTR23 tasks (IID design only; no new temporal data -> temporal confirmation
NOT_RUN). Runs ONLY if GATE_X2 and GATE_X3 are PASS (checked by run gate below). The unit body is the locked X3 unit
(research_v7.experiments.x3_development.unit) with the task loader replaced by the sha256-pinned X4 loader; design IID,
seeds 0..9, rng keys research_v6 make_rng(test_id, seed, "full|IID|task")."""
from __future__ import annotations

import json
from pathlib import Path

import research_v7.experiments.x3_development as X3
from research_v7.data.x4_tasks import TASKS, load

SEEDS = {"smoke": 1, "full": 10}
RES = Path(__file__).resolve().parents[1] / "results"


def gates_pass():
    try:
        return all(json.loads((RES / j / "verdict_full.json").read_text()).get(g) == "PASS"
                   for j, g in (("X2-SYNTH", "GATE_X2"), ("X3-DEV", "GATE_X3")))
    except FileNotFoundError:
        return False


def units(level):
    if level == "full" and not gates_pass():
        raise SystemExit("X4 not run: GATE_X2 and GATE_X3 must both be PASS (pre-registered)")
    tasks = list(TASKS) if level == "full" else ["cpu_activity"]
    return [dict(test_id="X4-01", design="IID", task=t, seed=s, unit_id=f"IID|{t}|{s}", level=level,
                 cost={"physiochemical_protein": 3, "superconductivity": 3}.get(t, 1))
            for t in tasks for s in range(SEEDS[level])]


def unit(u):
    X3.load_task = load
    return X3.unit(u)

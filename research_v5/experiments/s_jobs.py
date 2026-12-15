"""Track S W2 job S1-SIM (S1-01..S1-10): finite-bin ratio set from independent U_S/U_T, robust e-process on V."""
from __future__ import annotations

import time

from research_v5.common.core import MASTER_SEED, make_rng
from research_v5.track_s.sim import ShiftDesign, replicate

ALPHA, DELTA, TOTAL = 0.025, 0.025, 0.05
SIZES = {"smoke": dict(n_U=500, n_V=500, n_T=2000, J=(2,)),
         "screening": dict(n_U=2000, n_V=1000, n_T=5000, J=(2, 4)),
         "full": dict(n_U=10_000, n_V=5000, n_T=5000, J=(2, 4, 8))}
REPS = {"smoke": {"core": 100, "stress": 100}, "screening": {"core": 500, "stress": 500},
        "full": {"core": 5000, "stress": 1000}}
CHUNK = 250


def designs(level):
    Js = SIZES[level]["J"]
    D = []

    def add(test, name, J, kind, **kw):
        D.append(dict(test_id=test, design_id=f"J{J}|{name}", J=J, kind=kind, kw=kw))
    for J in Js:
        add("S1-01", "noshift|null", J, "core", ratio=1.0, target_gain=0.0)
        add("S1-02", "r2|null", J, "core", ratio=2.0, target_gain=0.0)
        add("S1-03", "r5|null", J, "core", ratio=5.0, target_gain=0.0)
        add("S1-04", "r10|null", J, "core", ratio=10.0, target_gain=0.0)
        add("S1-05", "r2|alt0.10", J, "core", ratio=2.0, target_gain=0.10)
        add("S1-05", "r5|alt0.10", J, "core", ratio=5.0, target_gain=0.10)
        add("S1-06", "r2|null_below-0.05", J, "core", ratio=2.0, target_gain=-0.05)
        add("S1-06", "r5|null_below-0.05", J, "core", ratio=5.0, target_gain=-0.05)
        add("S1-07", "r2|alt0.20", J, "core", ratio=2.0, target_gain=0.20)
        add("S1-07", "r1|alt0.10", J, "core", ratio=1.0, target_gain=0.10)
        # amendment A1 (after screening, before full): low-noise paired gains D = m + .3 Rademacher, same bins
        add("S1-05", "r2|alt0.10|lownoise", J, "core", ratio=2.0, target_gain=0.10, noise_scale=0.3)
        add("S1-05", "r5|alt0.10|lownoise", J, "core", ratio=5.0, target_gain=0.10, noise_scale=0.3)
        add("S1-06", "r2|null|lownoise", J, "core", ratio=2.0, target_gain=0.0, noise_scale=0.3)
        add("S1-06", "r5|null|lownoise", J, "core", ratio=5.0, target_gain=0.0, noise_scale=0.3)
    for J in Js[:2]:
        add("S1-08", "r2|withinbin|null", J, "stress", ratio=2.0, target_gain=0.0, within_bin=True)
        add("S1-09", "r2|concept0.2|null", J, "stress", ratio=2.0, target_gain=0.0, concept_drop=0.2)
        add("S1-10", "rare_p5e-5|null", J, "stress", ratio=1000.0, target_gain=0.0, q_last=0.05, p_last=5e-5)
        add("S1-10", "rare_p1e-3|null", J, "stress", ratio=50.0, target_gain=0.0, q_last=0.05, p_last=1e-3)
    return D


def s_task(t):
    d, level = t["design"], t["level"]
    des = ShiftDesign.make(d["J"], **d["kw"])
    sz = SIZES.get(level, SIZES["smoke"])
    rows = []
    for rep in t["reps"]:
        t0 = time.time()
        rng = make_rng(MASTER_SEED, "S", d["test_id"], rep, f"{level}|{d['design_id']}")
        r = replicate(des, rng, sz["n_U"], sz["n_V"], sz["n_T"], ALPHA, DELTA, 0.0, keep_W=False,
                      comparator_alpha=TOTAL)
        r.update(job_id="S1-SIM", test_id=d["test_id"], design_id=d["design_id"], replicate_id=rep, level=level,
                 alpha=ALPHA, delta_ratio=DELTA, kind=d["kind"], w_true_max=float(des.w_true.max()),
                 null_true=bool(des.target_gain <= 0.0), status="ok", runtime_s=time.time() - t0)
        rows.append(r)
    return rows


def s_tasks(level):
    out = []
    for d in designs(level):
        R = REPS[level][d["kind"]]
        for a in range(0, R, CHUNK):
            reps = list(range(a, min(R, a + CHUNK)))
            keys = [dict(test_id=d["test_id"], design_id=d["design_id"], replicate_id=r) for r in reps]
            out.append(dict(design=d, level=level, reps=reps, expected_keys=keys,
                            expected_keys_rows=[dict(k, job_id="S1-SIM", level=level) for k in keys]))
    return out

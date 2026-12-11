"""make_plan: registry jobs -> ops/plan.json for kq.py. One entry per Kaggle session (shard).

Fields: id (kernel slug source), kind cpu|gpu, cfg (runner config), deps (plan ids that must be DONE), gates
([{"job": "J1.2"}] results/<job>/status.json must PASS), spec (may run before its gates are known; accepted only if
they later PASS with the same defaults hash, D-003), prio (0 = critical path first), est_h, acc (pin to an alias),
datasets (Kaggle dataset refs, offline assets), pip (offline wheels), hold (not pushed).
Shard count rule: n_shards = ceil(est CPU-h / 1.5 h) so a CPU shard ends in ~25 min on 4 vCPU (several short
sessions refill faster than one long one and lose less on a failure; HMM-OPS-44), capped by the unit count.
"""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from experiments.runner import job_module  # noqa: E402


def shards(job, kind="cpu", gates=(), spec=False, prio=5, n_shards=None, **kw):
    units = job_module(job).units({})
    est_h = sum(u.get("est_s", 1) for u in units) / 3600
    n = n_shards or max(1, min(len(units), math.ceil(est_h / 1.5)))
    out = []
    for k in range(n):
        out.append(dict(id=f"{job}-s{k}of{n}", kind=kind, cfg=dict(job=job, shard=k, n_shards=n, budget_h=11.0),
                        gates=[dict(job=g) for g in gates], spec=spec, prio=prio, est_h=round(est_h / n, 3), **kw))
    return out


def plan_now():
    p = []
    p += shards("J0.GPU", kind="gpu", prio=0, acc="e01", nomerge=True)                    # RTX pipeline probe
    for a in ("e02", "e03"):
        p += [dict(j, id=f"J0.CPU-{a}") for j in shards("J0.CPU", prio=0, acc=a, nomerge=True)]   # CPU queue probes (QR-A01)
    p += shards("J1.5", gates=["J1.2"], prio=1, n_shards=2)                 # critical path: G1c
    return p


if __name__ == "__main__":
    plan = plan_now()
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "ops", "plan.json")
    json.dump(plan, open(out, "w"), indent=1)
    for j in plan:
        print(j["id"], j["kind"], j.get("acc", ""), j["est_h"])

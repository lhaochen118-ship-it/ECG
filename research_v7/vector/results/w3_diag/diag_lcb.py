"""POST-HOC DIAGNOSTIC (not a registered test; run after the W3 full read). Decomposes the VECTOR lower bound on real
W3 units at the best single-candidate step a = t e_k (t from the T13 ray, and t = 1) into: the plug-in gain 2a'b_hat - a'Qa,
structural bias 2R||Ma||, eps_S/eps_T terms, noise term, population terms. Uses the PRIMARY arm settings
(population, coord, R = 2||theta_S||, eps .02, sigma .5). Seeds 0..2 of the full design. Output: diag.json, DIAG.md."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from research_v7.vector.core import certificate as VC          # noqa: E402
from research_v7.vector.experiments import w3_replay as M      # noqa: E402

CAP = []
_orig = VC.prepare


def _cap(*a, **k):
    p = _orig(*a, **k)
    CAP.append((p, k))
    return p


VC.prepare = _cap
_oc = VC.certify


def _cc(p, y, *a, **k):
    for i, c in enumerate(CAP):
        if c[0] is p and len(c) == 2:
            CAP[i] = (c[0], c[1], y)
    return _oc(p, y, *a, **k)


VC.certify = _cc
out = []
units = [u for u in M.units("full") if u.get("fam") == "real" and u["seed"] < 3]
for u in units:
    CAP.clear()
    M.unit(u)
    # primary arm = the R_MULT 2.0, eps .02 population call: the 7th prepare call (grid order R .5,1,2,4 x eps 0,.02,.05)
    p, kw, y = CAP[7]
    assert kw["mode"] == "population" and abs(kw["eps_s"] - 0.02) < 1e-12
    bh = VC.b_hat(p, y)
    K = len(bh)
    rows = []
    for k in range(K):
        e = np.eye(K)[k]
        t, _ = VC.ray_optimum(p, bh, e)
        for lab, a in (("ray", t * e), ("t1", e)):
            pen = VC.penalties(p, a)
            s1 = a.sum()
            rows.append(dict(k=k, step=lab, t=float(a.sum()), plug_in=float(2 * a @ bh - a @ p.Q @ a),
                             pen=[float(2 * x) for x in pen], pop=float(2 * p.tb * s1 + p.tq * s1 * s1),
                             lcb=float(VC.lcb(p, bh, a))))
    best = max(rows, key=lambda r: r["plug_in"])
    out.append(dict(unit=u["unit_id"], tb=p.tb, tq=p.tq, m=int(p.DT.shape[0]), best=best, rows=rows))
    print(u["unit_id"], "m", p.DT.shape[0], "best plug-in %.4f" % best["plug_in"], "pen", np.round(best["pen"], 4),
          "pop %.4f" % best["pop"], "lcb %.4f" % best["lcb"], flush=True)
d = Path(__file__).parent
(d / "diag.json").write_text(json.dumps(out, indent=1))

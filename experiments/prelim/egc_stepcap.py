"""Single-factor follow-up to E2 (sigma=0.5): the 32-step cap was binding in all seeds.
Re-run EGC only with max_steps=64 (same seeds, same data). One factor, one level."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
from ecl import EGC
import egc_selective as E

res = []
for seed in [0, 1, 2]:
    rng = np.random.default_rng(1000 + seed)
    X = E.draw(1000, rng); y = E.f_mix(X) + 0.5 * rng.normal(size=1000)
    Xt = E.draw(10000, rng); ft = E.f_mix(Xt)
    Xe = E.draw(4000, rng, extrap=True); fe = E.f_mix(Xe)
    m = EGC(random_state=seed, max_steps=64).fit(X, y); m.refit(X, y)
    res.append(dict(seed=seed, in_=E.rmse(m.predict(Xt, refit=True), ft), ex=E.rmse(m.predict(Xe, refit=True), fe),
                    certified=len(m.steps_), path=len(m.path_)))
    print(res[-1], flush=True)
a = np.array([[r["in_"], r["ex"]] for r in res])
print("EGC-refit max_steps=64  in %.3f±%.3f  ex %.3f±%.3f" % (a[:, 0].mean(), a[:, 0].std(), a[:, 1].mean(), a[:, 1].std()))
json.dump(res, open(os.path.join(os.path.dirname(__file__), "results", "egc_stepcap.json"), "w"), indent=1)

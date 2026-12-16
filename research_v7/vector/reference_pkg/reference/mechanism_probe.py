"""Unregistered mechanism probe: fixed shared-intercept known model, T15.
Not a full W2 benchmark. Compare pooled VECTOR ray to pooled scalar and local
per-bin Hoeffding. Both pooled methods exploit the same shared-mean assumption.
"""
import json
import numpy as np
from .vector_core import noise_radius
def probe():
    rng=np.random.default_rng(880721)
    reps=2000; J=8; h=.1; alpha=.05; rows=[]
    for p in [.5,.6]:
        for n in [128,512,2048]:
            k=rng.binomial(n//J,p,size=(reps,J))
            ph=k.sum(axis=1)/n
            pj=k/(n//J)
            # Ridge lambda0 negligible but formula here is exact unregularized shared intercept.
            # Scalar orthogonal noise rank=1, W columns collinear.
            vector_lower=ph-noise_radius(alpha,.5,1)/np.sqrt(n)
            scalar_lower=ph-np.sqrt(np.log(1/alpha)/(2*n))
            local_lower=pj-np.sqrt(np.log(J/alpha)/(2*(n//J)))
            va=np.clip((vector_lower-.5)/h,0,1)
            sa=np.clip((scalar_lower-.5)/h,0,1)
            la=np.clip((local_lower-.5)/h,0,1)
            def gain(a): return 2*h*a*(p-.5)-(h*a)**2
            rows.append({"p":p,"J":J,"nV":n,"reps":reps,
            "vector_any_rate":float(np.mean(va>0)),
            "pooled_scalar_any_rate":float(np.mean(sa>0)),
            "local_any_rate":float(np.mean(np.any(la>0,axis=1))),
            "local_active_mass":float(np.mean(la>0)),
            "vector_gain_avg":float(np.mean(gain(va))),
            "pooled_scalar_gain_avg":float(np.mean(gain(sa))),
            "local_gain_avg":float(np.mean(gain(la)))})
    return {"status":"unregistered_diagnostic_only","seed":880721,
            "model":"known common intercept; independent Bernoulli source observations, target bins uniform; exact population mean and fixed candidate; not a native dataset",
            "note":"Pooled scalar is a strong comparator and may outperform VECTOR bound in rank one. Not proof of novelty or general superiority.",
            "rows":rows}
if __name__=="__main__": print(json.dumps(probe(),indent=2))

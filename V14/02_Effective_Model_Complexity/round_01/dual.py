"""Independent upper certificate using a scalar support price.
All algebra in total Brier units until reporting.
"""
import numpy as np
from scipy.optimize import minimize_scalar,brentq,minimize
from scipy.special import logsumexp
from solve import solve,evaluate
def bound(S,x):
    c,b,B,p,A,E=S
    n=p/(1-p)
    g=c-2*B@x
    m=g.max()
    z0=(E/A)**(n+1)
    def value(d):
        z=max(z0,(p*E/d)**(n+1))
        h=min(A*z,E*z**p)-d*z
        # lambda - max(g), calculated in log coordinates
        def fun(t):
            with np.errstate(divide='ignore'):
                loggap=np.logaddexp(t,np.log(m-g))
            return logsumexp((n+1)*np.log(b)+n*(np.log(d)-loggap))
        root=brentq(fun,-600,600,xtol=1e-13)
        lam=m+np.exp(root+1.e-11)
        return x@B@x+max(0.,lam)+h
    a=minimize_scalar(value,method='bounded',bounds=(.01*A,A),options=dict(xatol=1e-11))
    return min(value(A),value(p*A),a.fun)
def scalar(S):
    return [t[0] if isinstance(t,np.ndarray) else t for t in S]
def check_gap(S):
    R=scalar(S)
    c,b,B,p,A,E=R
    x,h,gap=solve(S,100)
    def branch(y):
        u=y[:-1]
        v=b@u**p
        return (c@u-u@B@u-y[-1])+np.array([A*v**(1/p),E*v])
    def jac(y):
        u=y[:-1]
        v=b@u**p
        return np.column_stack([c-2*B@u+np.outer([A*v**(1/p-1),E*p],b*u**(p-1)),[-1.,-1.]])
    res=minimize(lambda y:-y[-1],np.r_[np.maximum(x[0],1e-14),h],method='SLSQP',
        constraints=[dict(type='ineq',fun=branch,jac=jac),dict(type='ineq',fun=lambda y:1-y[:-1].sum())],
        bounds=[(1e-14,1.)]*len(c)+[(None,None)],options=dict(ftol=1e-13,maxiter=500))
    y=np.maximum(res.x[:-1],0)
    y/=max(1.,y.sum())
    v=evaluate(S,y[None]).item()
    up=min(bound(R,y),bound(R,x[0]))
    assert max(v,h.item())<=up+1e-9
    return dict(success=bool(res.success),old_gap=gap.item()/128,initial=h.item()/128,
        candidate=v/128,dual_upper=up/128,dual_gap=(up-max(h.item(),v))/128)

def test():
    from solve import state
    from factorial import inspect,jobs
    import pandas as pd,json
    rng=np.random.default_rng(14211)
    worst=-np.inf
    for j in range(128):
        k=2+j%7
        v=rng.normal(size=(k,8))
        B=(v@v.T)[None]
        S=state(rng.normal(8,4,(1,k)),rng.uniform(.1,2.,(1,k)),B[0].diagonal()[None],B,24)
        x,h,gap=solve(S,100)
        R=scalar(S)
        ub=bound(R,x[0])
        cand=rng.dirichlet(np.ones(k+1),1000)[:,:k]
        worst=max(worst,max(evaluate(S,cand).max(),h.item())-ub)
        assert worst<1e-9
    s=inspect(jobs(),pd.read_csv('external_paired.csv.gz'),get_state=True)
    record=check_gap(s)
    print(json.dumps(dict(random_states=128,random_candidates=128000,max_excess=worst,churn=record),indent=2))
if __name__=='__main__':test()

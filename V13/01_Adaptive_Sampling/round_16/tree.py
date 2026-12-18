"""Two acquisition stages with optional stopping after stage one. Solver checks only."""
import numpy as np
from scipy.optimize import linprog
from policy import D,release
import pandas as pd

def tree(q,w,a,Q,l,m,price,static=False,J=32):
    # q[i,y,k] is reference path mass, excluding chance. k=0 is stop.
    # w[i,y,k,z] = probability of y,z on that route, never a policy mass.
    I,Y,K=q.shape;N=q.size
    assert w.shape==a.shape==Q.shape==l.shape==m.shape
    assert np.max(abs(q-q[:,:1,:]))<1e-12 and abs(q[:,0].sum()-1)<1e-10
    assert np.max(abs(w.sum(-1)-w.sum(-1)[:,:,:1]))<1e-12
    assert abs(w[:,:,0].sum((1,2))-1).max()<1e-10
    E=np.eye(N).reshape(I,Y,K,N);S=E.sum(2)
    A=np.vstack([S[:,0].sum(0),(S[:,1:]-S[:,:1]).reshape(-1,N)])
    if static:A=np.vstack([A,(E[:,1:]-E[:,:1]).reshape(-1,N)])
    rhs=np.zeros(len(A));rhs[0]=1
    prob=q.ravel()
    cost=price*(np.arange(K)>0)
    def evaluate(x):
        shape=x.shape
        r=x.reshape(-1,I,Y,K,1)
        s,c=release(r,Q,a,l,m)
        return ((w*(r*(c*s*(a-Q*s)-cost[:,None]))).sum(-1)).reshape(shape)
    grid=np.unique(np.r_[.05,np.maximum(.05,np.arange(1,J+1)*4/J),1.])
    vs=evaluate(np.broadcast_to(grid[:,None],(len(grid),N)))
    slopes=np.diff(vs,axis=0)/np.diff(grid)[:,None]
    assert np.max(np.diff(slopes,axis=0))<1e-9
    lo=.05*prob
    bounds=np.column_stack([np.zeros(slopes.size),(np.diff(grid)[:,None]*prob).ravel()])
    sol=linprog(-slopes.ravel(),A_eq=np.tile(A,(1,len(slopes))),b_eq=rhs-A@lo,bounds=bounds,method='highs')
    assert sol.success
    mass=lo+sol.x.reshape(-1,N).sum(0)
    assert abs(A@mass-rhs).max()<1e-7
    achieved=evaluate(mass/prob)@prob
    chord=vs[0]@prob-sol.fun
    assert achieved>=chord-1e-8
    # Independent continuous upper bound using monotonicity of concave slopes.
    # Extra value above the chord on segment j is bounded by the smaller of the
    # two supporting secant extensions from its adjacent segments.
    left=np.vstack([np.full(N,np.inf),slopes[:-1]])
    right=np.vstack([slopes[1:],-cost[np.arange(N)%K]*w.sum(3).ravel()])
    gap=(np.maximum(0,np.minimum(left-slopes,slopes-right))*np.diff(grid)[:,None]).max(0)@prob
    return achieved,chord+gap,vs[np.where(grid==1.)[0][0]]@prob
if __name__=='__main__':
    rng=np.random.default_rng(16501)
    rows=[]
    for seed in range(40):
        I=2;Y=2;K=3
        # Synthetic valid probability flows. Cap shapes are stress-test inputs.
        root=rng.dirichlet([2,2])
        q=root[:,None,None]*np.broadcast_to([.4,.3,.3],(I,Y,K))
        w=rng.dirichlet([1.,1.],size=(I,Y,K))*rng.dirichlet([1.,1.],I)[:,:,None,None]
        shape=w.shape
        Q=rng.uniform(.1,3,shape);a=rng.uniform(-.5,5,shape)
        l=rng.uniform(.1,5,shape);m=rng.uniform(-4,5,shape)
        # There is no second chance event for stop.
        for inp in [Q,a,l,m]:inp[:,:,0,1]=inp[:,:,0,0]
        params=[q,w,a,Q,l,m,.03]
        f,g,ref=tree(*params,static=True,J=128)
        v,u,_=tree(*params,J=128)
        p,r,_=tree(*params,J=16)
        assert v>=ref-1e-8 and f>=ref-1e-8 and v<=r+1e-8 and p<=u+1e-8 and f<=u+1e-8,(seed,ref,f,g,v,u,p,r)
        rows.append([seed,ref,f,g,v,u,v-g,r-p])
    df=pd.DataFrame(rows,columns='index reference static static_upper adaptive adaptive_upper strict_lower coarse_bound'.split())
    df.to_csv(D/'tree.csv',index=False)
    print(len(df),(df.strict_lower>1e-7).sum(),df.strict_lower.mean())

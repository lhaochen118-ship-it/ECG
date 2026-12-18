"""Small finite-population check with outcome-dependent second law."""
import numpy as np
from moment import solve
from itertools import product
def verify():
    rng=np.random.default_rng(1313)
    worst=0.
    for n in range(4,8):
        for trial in range(8):
            b=rng.uniform(.1,.7,n)
            delta=np.stack([-b,.8*b],axis=1)
            C=rng.dirichlet([1.,1.],n)
            u,g,_,ratio=solve(delta,C,b,1.15*b)
            if n==4:
                cand=b[:,None]*[1.02,1.08,1.2,1.45,1.8,2.5,4.,8.,1.15]
                gr=np.exp((C[:,None,:]*np.log(cand[:,:,None]+delta[:,None,:])).sum(2))
                idx=np.indices((9,)*n).reshape(n,-1)
                a=(np.arange(n)[:,None],idx)
                assert abs((gr[a].sum(0)/cand[a].sum(0)).max()-ratio)<1e-12
            d=delta[np.arange(n),rng.integers(2,size=n)]
            p=g/g.sum()
            q=np.exp(np.sign(d)[:,None]*g[None,:])
            np.fill_diagonal(q,0)
            q/=q.sum(1)[:,None]
            joint=p[:,None]*q
            x=u+d
            wealth=(x/p/x.sum())[:,None]*x[None,:]/np.where(q>0,q,1)/(x.sum()-x[:,None])
            assert np.count_nonzero(joint)==n*(n-1)
            assert abs((joint*wealth).sum()-1)<1e-12
            clocks=rng.exponential(size=(40000,n))
            a=(clocks/p).argmin(1)
            rem=clocks-(clocks/p).min(1)[:,None]*p
            j=(rem/np.where(q[a]>0,q[a],np.nan))
            k=np.nanargmin(j,axis=1)
            assert (k!=a).all()
            v=wealth[a,k]
            z=abs(v.mean()-1)/(v.std()/len(v)**.5)
            worst=max(worst,z)
            assert z<5
    print('32 pair systems, max MC z',worst)
if __name__=='__main__':verify()

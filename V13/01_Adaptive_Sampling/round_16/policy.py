"""Policy code sees public probabilities and the revealed prefix only."""
import ctypes as ct,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent
dll=ct.CDLL(str(D/'solve.so')).allocate
dll.argtypes=[ct.c_int]*4+[np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')]*9
dll.restype=ct.c_int
def solve(pi,Q,A,L,M,P,grid=None):
    if grid is None:grid=np.unique(np.r_[.05,np.arange(1,33)/8])
    R,N,K=A.shape
    assert pi.shape==Q.shape==(R,N) and A.shape==L.shape==M.shape==P.shape
    assert grid[0]>0 and np.all(np.diff(grid)>0) and 1 in grid
    data=[np.ascontiguousarray(x,dtype=float) for x in (pi,Q,A,L,M,P,grid)]
    assert all(np.isfinite(u).all() for u in data)
    assert (pi>0).all() and np.max(abs(pi.sum(1)-1))<1e-11 and np.max(abs(P.sum(2)-1))<1e-10
    assert min(Q.min(),L.min(),P.min())>=0
    x=np.zeros_like(data[0]);out=np.zeros((R,3))
    rc=dll(R,N,K,len(grid),*data,x,out)
    assert rc==0 and np.isfinite(out).all(),rc
    assert np.max(abs((pi*x).sum(1)-1))<1e-10 and x.min()>=grid[0]-1e-10 and x.max()<=grid[-1]+1e-10
    return x,out
def release(x,q,a,l,m):
    a=np.maximum(0.,a)
    peak=np.where(q>0,np.minimum(1.,a/np.maximum(2*q,1e-300)),1.)
    b=l*a
    best=np.minimum(peak,2*a/np.maximum(2*q+b+np.hypot(2*q,b),1e-300))
    step=np.where(l>0,np.clip((m-np.log(x))/np.maximum(l,1e-300),best,peak),peak)
    step=np.where(a>0,step,0.)
    coin=np.where(step>0,np.exp(np.minimum(0.,m-l*step-np.log(x))),0.)
    return step,coin
def geometry(F,C):
    assert F.shape==C.shape and len(F)==128
    for p in (F,C):assert p.min()>=0 and abs(p.sum(1)-1).max()<1e-10
    d=C-F+.5*((F*F-C*C).sum(1))[:,None]
    q=.5*((F-C)**2).sum(1)
    w=np.maximum(1e-9,-d.min(1))
    return d,q,w
def penalty(L):
    return np.maximum(np.log(100),-1-np.log(.0064*L))+1e-10
def plan(F,C,obs,label,eta=.9,temp=.5,grid=None):
    R,t=obs.shape
    d,q,w=geometry(F,C)
    available=np.ones((R,len(w)),bool)
    available[np.arange(R)[:,None],obs]=False
    rem=np.nonzero(available)[1].reshape(R,len(w)-t)
    y=d[obs,label]
    suffix=lambda a:a[:,::-1].cumsum(1)[:,::-1]
    H=w[rem].sum(1)
    mass=(suffix(w[obs])+H[:,None])/eta
    B=mass+suffix(y)
    num=(np.log(mass)+np.log1p(eta*y/w[obs])).sum(1)
    Q=q[rem].sum(1)
    total_log=num-np.log(B).sum(1)
    L=(1/B).sum(1)
    stopM=total_log-penalty(L)+L*Q
    pi=w[rem]/H[:,None]
    # Regimes shared across the batch. No estimator names or task ids.
    sharp=(C*C)/(C*C).sum(1,keepdims=True)
    laws=np.stack([F,.5*(F+C),C,sharp],axis=-1)
    laws=.99*laws+.01/F.shape[1]
    logprior=temp*np.log(laws[obs,label]).sum(1)
    weights=np.exp(logprior-logprior.max(1,keepdims=True))
    weights/=weights.sum(1,keepdims=True)
    mu=(d[:,:,None]*laws).sum(1)
    totals=mu[rem].sum(1)
    joint=laws[rem]*weights[:,None,None,:]
    P=joint.sum(-1)
    Qnew=np.maximum(0.,Q[:,None]-q[rem])
    A=Qnew[:,:,None]+np.einsum('rijk,rik->rij',joint,totals[:,None,:]-mu[rem])/P
    A0=Q+(weights*totals).sum(-1)
    dy=d[rem]
    Bnew=H[:,None,None]/eta+dy
    logw=num[:,None,None]+np.log(H[:,None,None]/eta)+np.log1p(eta*dy/w[rem,None])-np.log(Bnew)
    ll=1/Bnew
    for col in B.T:
        denom=col[:,None,None]+dy
        assert denom.min()>0
        logw-=np.log(denom)
        ll+=1/denom
    l=ll*Qnew[:,:,None]
    M=logw-penalty(ll)+l
    x,val=solve(pi,Qnew,A,l,M,P,grid)
    s0,c0=release(1,Q,A0,L*Q,stopM)
    stopval=c0*s0*(A0-s0*Q)
    return rem,pi,x,val,stopval,(s0,c0),(Qnew,A,l,M,P),(B,num,H)

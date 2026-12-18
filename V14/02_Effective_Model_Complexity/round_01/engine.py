"""V14.2 public conditioning and prefix decision. Import V13 via PYTHONPATH."""
import numpy as np
from time import perf_counter
from run import design
from api import public,prefix
from retry import expand
from solve import solve,evaluate,TOL
from hashlib import sha256

def prepare(F,M,C,key,fixed=None):
    bank=np.concatenate([M[None],C])
    V,o,q,w,rho,stake=design(F,bank,key)
    w0=design(F,M[None],key)[3]
    w=np.maximum(w0,.5*w) if fixed is None else fixed
    worst=np.maximum(1.e-14,-V.min(-1)-o-rho*q)
    et=stake*np.minimum(1.,(w[:,None]/worst).min(0))
    et[0]=stake
    assert (et*worst/w[:,None]<=stake+1e-10).all()
    return (V,o,q,w,rho,et[None,None]),np.r_[.5,np.full(len(C),.5/len(C))]

def indices(clk,w):
    return (clk/w).argsort(1)[:,:24]

def query_prefix(I,query,classes):
    assert I.shape[1]==24 and np.all(np.diff(np.sort(I,axis=1),axis=1)>0)
    labels=np.array([[query(r,int(i)) for i in path] for r,path in enumerate(I)])
    assert labels.dtype.kind in 'iu' and labels.min()>=0 and labels.max()<classes
    return labels

def decide(pub,pi,I,Y):
    t0=perf_counter()
    S=prefix(pub,I,Y,pi)
    t1=perf_counter()
    x,h,gap=solve(S,100)
    assert np.max(abs(evaluate(S,x)-h))<1e-8
    X=expand(x,S)
    v=evaluate(S,X)
    assert np.isfinite(v).all()
    valid=(h>TOL)&(v>=0)
    X*=valid[:,None]
    assert np.min(X)>=0 and np.max(X.sum(1))<1+1e-10
    return X,h/128,v*valid/128,gap/128,(t1-t0)*1000,(perf_counter()-t1)*1000

def keyhash(i):
    return sha256(np.asarray(i,dtype='<i4').tobytes()).hexdigest()[:24]

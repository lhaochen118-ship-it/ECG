"""Signed terminal reward on 2 by 2 ordered blocks. MILP is an independent oracle."""
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

def solve(q,c,h,safe=False):
    # h[i,y,j,z] includes class weights and signed reward if switched.
    K=c.shape[1]
    assert q.shape==(2,2) and c.shape==h.shape==(2,K,2,K)
    assert abs(q.sum()-1)<1e-11 and (q>=0).all() and (c>=0).all()
    lo=np.broadcast_to(.05*q[:,None,:],c.shape[:-1])
    if safe:lo=np.maximum(lo,np.minimum(q[:,None,:],c.max(-1)))
    hi=np.broadcast_to(4*q[:,None,:],lo.shape)
    lower=lo.sum(-1).max(1)
    upper=hi.sum(-1).min(1)
    L=max(lower[0],1-upper[1])
    U=min(upper[0],1-lower[1])
    assert L<=U+1e-12
    edges=np.concatenate([lo[...,None],c.clip(lo[...,None],hi[...,None]),hi[...,None]],axis=-1)
    roots=edges[:,:,0,:,None]+edges[:,:,1,None,:]
    grid=np.unique(np.r_[L,U,q[0].sum(),roots[0].ravel(),1-roots[1].ravel()].clip(L,U))
    a=np.stack([grid,1-grid],axis=1)[:,:,None,None]
    left=np.maximum(lo[None,:,:,0,None],a-hi[None,:,:,1,None])
    right=np.minimum(hi[None,:,:,0,None],a-lo[None,:,:,1,None])
    z=np.concatenate([np.broadcast_to(edges[None,:,:,0,:],(len(grid),2,K,K+2)),a-edges[None,:,:,1,:]],axis=-1)
    z=z.clip(left,right)
    value=np.zeros_like(z)
    for j,m in enumerate((z,a-z)):
        for k in range(K):
            value+=h[None,:,:,j,k,None]*np.minimum(m,c[None,:,:,j,k,None])
    opt=value.max(-1).sum((1,2)).argmax()
    x=np.take_along_axis(z[opt],value[opt].argmax(-1)[...,None],axis=-1)
    ans=np.concatenate([x,a[opt]-x],axis=-1)
    assert np.all(ans+1e-11>=lo) and np.all(ans<=hi+1e-11)
    assert np.max(abs(ans.sum(-1)-a[opt,:,:,0]))<1e-11
    return ans,(np.minimum(ans[...,None],c)*h).sum()

def oracle(q,c,h,safe):
    # x continuous, r=min(x,c) continuous, z binary. Big M=4 after capping c.
    K=c.shape[1]
    n=4*K
    m=n*K
    floor=np.broadcast_to(.05*q[:,None,:],(2,K,2))
    if safe:floor=np.maximum(floor,np.minimum(q[:,None,:],c.max(3)))
    ceil=np.broadcast_to(4*q[:,None,:],floor.shape)
    cap=c.clip(0,4).ravel()
    bounds=Bounds(np.r_[floor.ravel(),np.zeros(2*m)],np.r_[ceil.ravel(),cap,np.ones(m)])
    A=np.eye(n).reshape(2,K,2,n).sum(2)
    eq=np.vstack([A[:,0].sum(0),(A[:,1:]-A[:,:1]).reshape(-1,n)])
    rhs=np.r_[1.,np.zeros(len(eq)-1)]
    X=np.eye(n).repeat(K,0)
    I=np.eye(m)
    cons=[LinearConstraint(np.pad(eq,((0,0),(0,2*m))),rhs,rhs),
          LinearConstraint(np.c_[-X,I,0*I],-np.inf,0),
          LinearConstraint(np.c_[-X,I,4*I],0,np.inf),
          LinearConstraint(np.c_[0*X,I,-4*I],cap-4,np.inf)]
    z=milp(np.r_[np.zeros(n),-h.ravel(),np.zeros(m)],integrality=np.r_[np.zeros(n+m),np.ones(m)],
           bounds=bounds,constraints=cons,options={'mip_rel_gap':0.})
    assert z.success
    return -z.fun
if __name__=='__main__':
    rng=np.random.default_rng(1502)
    errors=[];miss=[]
    for K in (2,3):
        for j in range(32):
            q=rng.uniform(.1,1,(2,2))
            if j%6==0:np.fill_diagonal(q,0.)
            q=q/q.sum()
            c=q[:,None,:,None]*np.exp(rng.normal(size=(2,K,2,K)))
            h=rng.uniform(-1,1,c.shape)
            for safe in (True,False):
                x,val=solve(q,c,h,safe)
                obj=oracle(q,c,h,safe)
                errors.append(abs(val-obj))
                y,_=solve(q,c,h.clip(min=0),safe)
                miss.append(val-(np.minimum(y[...,None],c)*h).sum())
    print(len(errors),max(errors),sum(x>1e-8 for x in miss),min(miss))
    assert max(errors)<1e-6 and min(miss)>-1e-10

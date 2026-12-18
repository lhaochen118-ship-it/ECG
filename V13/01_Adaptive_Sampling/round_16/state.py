from policy import *
def state(F,C,obs,label,eta=.9,temp=.5,grid=None):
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
    x=val=None
    s0,c0=release(1,Q,A0,L*Q,stopM)
    stopval=c0*s0*(A0-s0*Q)
    return rem,pi,x,val,stopval,(s0,c0),(Qnew,A,l,M,P),(B,num,H)

"""Public terminal policy. Arrays indexed by path, remaining item, possible class."""
import numpy as np

def kl(p,pi):
    return (p*np.log(p/pi)).sum(1)

def contract(pi,p):
    # By convexity KL((1-t)pi+t*p || pi) <= t*KL(p||pi).
    t=np.minimum(1.,.05/np.maximum(kl(p,pi),1e-100))
    v=pi+t[:,None]*(p-pi)
    assert (v>=.05*pi-1e-15).all() and np.max(abs(v.sum(1)-1))<1e-12
    assert kl(v,pi).max()<.05+1e-12
    return v

def allocate(pi,m,prior,full=None):
    # All transfers are row-local. Work only on prefixes with both source and sink.
    p=pi.copy()
    mx=m.max(2)
    active=np.flatnonzero((mx<0).any(1)&(mx>0).any(1))
    if not len(active):return p
    b=pi[active]
    room=b*np.minimum(.95,-np.expm1(np.minimum(mx[active],0)))
    v=m[active]
    limit=np.full_like(b,np.log(4.))
    if full is not None:
        limit=np.clip(np.where(v>=0,full[active],np.inf).min(2)-1e-10,0.,np.log(4.))
    cap=np.expm1(np.clip(v,0.,limit[:,:,None]))*b[:,:,None]
    order=np.argsort(cap,axis=2,kind='stable')
    ends=np.take_along_axis(cap,order,axis=2)
    prob=np.take_along_axis(prior[active],order,axis=2)
    slopes=prob[:,:,::-1].cumsum(2)[:,:,::-1]
    widths=np.diff(ends,axis=2,prepend=0.)
    n=len(active)
    lengths=widths.reshape(n,-1)
    ranks=np.argsort(-np.where(widths>0,slopes,0).reshape(n,-1),axis=1,kind='stable')
    seq=np.take_along_axis(lengths*(slopes.reshape(n,-1)>0),ranks,axis=1)
    used=np.minimum(seq.cumsum(1),room.sum(1)[:,None])
    inc=np.zeros_like(seq)
    np.put_along_axis(inc,ranks,np.diff(used,axis=1,prepend=0.),axis=1)
    add=inc.reshape(cap.shape).sum(2)
    p[active]+=add-room*(add.sum(1)/room.sum(1))[:,None]
    return contract(pi,p)

def actions(pi,p,margin,LQ,low):
    slack=margin-np.log(p/pi)
    mass=p*np.exp(np.minimum(slack,0.))
    step=np.where(LQ>0,np.minimum(1.,low+np.maximum(0.,slack)/np.maximum(LQ,1e-200)),1.)
    return mass,step

def design(pi,m,prior,full):
    static=pi*prior.max(2)
    return dict(UniformCoin=pi,Flow=allocate(pi,m,prior),Strict=allocate(pi,m,prior,full),
                Static=contract(pi,.05*pi+.95*static/static.sum(1)[:,None]))

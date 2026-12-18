"""Rao-Blackwellized comparison on a random reference block of ordered pairs."""
import numpy as np,pandas as pd,hashlib
from study import prep,paths,BASELINE,idx,get,geometry,panel
from tree import transport
from concurrent.futures import ProcessPoolExecutor
from terminal import suffix
from pathlib import Path
from functools import lru_cache
@lru_cache(None)
def forecasts(ph):return np.load('models/'+ph+'.npz')
def settings(ph):
    return {'legacy':(256,120120),'new':(256,120120),'extra':(256,131313),'validation':(512,141414),
            'cal':(192,14404),'random':(256,14402),'openml':(512,14403)}[ph]
def build(delta,q,w,eta,rho,low,a,obs,remaining,i,j):
    H=w[remaining].sum(1)
    Q=q[remaining].sum(1)
    A=(suffix(w[a])+H[:,None])/eta
    start=(np.log(A)+np.log1p(eta*(obs+rho*q[a])/w[a])).sum(1)
    A=A+suffix(obs)+rho*(suffix(q[a])+Q[:,None])
    A=np.column_stack([A,H/eta+rho*Q])
    B=(H[:,None]-w[i])/eta
    pi=w[i][:,:,None]*w[j][:,None,:]/(H[:,None,None]*eta*B[:,:,None])
    pi=np.where(i[:,:,None]==j[:,None,:],0.,pi)
    pi/=pi.sum((1,2),keepdims=True)
    v=delta[i][:,:,:,None,None]+delta[j][:,None,None,:,:]
    tail=Q[:,None]-q[i]
    Dlast=(B+rho*tail)[:,:,None,None,None]+delta[j][:,None,None,:,:]
    num1=np.log(H[:,None,None]/eta)+np.log1p(eta*(delta[i]+rho*q[i][:,:,None])/w[i][:,:,None])
    num2=np.log(B)[:,:,None,None]+np.log1p(eta*(delta[j]+rho*q[j][:,:,None])/w[j][:,:,None])[:,None,:,:]
    # Impossible diagonal pairs have zero weight. Exclude them from denominator checks.
    valid=pi[:,:,None,:,None]>0
    Dlast=np.where(valid,Dlast,1.)
    assert (Dlast>0).all()
    logw=start[:,None,None,None,None]+num1[:,:,:,None,None]+num2[:,:,None,:,:]-np.log(Dlast)
    L=np.ones_like(v)/Dlast
    for col in A.T:
        x=np.where(valid,col[:,None,None,None,None]+v,1.)
        assert (x>0).all()
        logw-=np.log(x)
        L+=1/x
    qr=np.maximum(0,tail[:,:,None]-q[j][:,None,:])
    lq=L*qr[:,:,None,:,None]
    margin=logw+(1-low)*lq-np.maximum(np.log(100),-1-np.log(.0064*L))-1e-10
    cap=pi[:,:,None,:,None]*np.exp(np.clip(margin,-700,np.log(4.)+1e-10))
    return pi,cap,margin,lq,qr
def unit(arg):
    ph,k=arg
    R,offset=settings(ph)
    row,data,clock=prep(ph,k,'main',R,offset)
    job=tuple(row[c] for c in idx)
    z,h=paths(data,clock,BASELINE)
    reach=z[:,0]>=24
    vals=np.zeros((3,6))
    if reach.any():
        F,C,y,_=get(job,True)
        d,q,w,*_=data[0]
        eta,rho,low,*_=data[1]
        delta=geometry(F,C)[0]
        pred=forecasts(ph)[str(k)]
        for ix in np.array_split(np.flatnonzero(reach),max(1,int(np.ceil(reach.sum()*C.shape[1]**2/10000)))):
            a=h[ix,:22]
            mask=np.ones((len(a),128),bool)
            mask[np.arange(len(a))[:,None],a]=False
            u=np.flatnonzero(mask)%128
            u=u.reshape(len(a),106)
            # Adjacent rank pairs in the remaining set. The hidden race supplies
            # only a block, never an exact future draw, to the optimizer.
            def block(which):
                pos=np.argmax(u==h[ix,which,None],axis=1)
                return u[np.arange(len(u))[:,None],2*(pos//2)[:,None]+np.arange(2)]
            i,j=block(22),block(23)
            pi,cap,m,lq,qr=build(delta,q,w,eta,rho,low,a,d[a],u,i,j)
            designs=[transport(pi,pr[i],pr[j],cap,safe) for pr,safe in [(pred,True),(C,True),(pred,False)]]
            # Counterfactual scoring below. The policy above never sees y on the remainder.
            rr=np.arange(len(i))[:,None,None]
            ii=np.arange(2)[None,:,None]
            jj=np.arange(2)[None,None,:]
            pick=(rr,ii,y[i][:,:,None],jj,y[j][:,None,:])
            m=m[pick];lq=lq[pick]
            D=d[u].sum(1)[:,None,None]-d[i][:,:,None]-d[j][:,None,:]
            def score(x):
                corr=np.log(np.divide(pi,x,out=np.ones_like(pi),where=x>0))
                slack=m+corr
                mass=x*np.exp(np.minimum(0,slack))
                step=np.where(lq>0,np.minimum(1,low+np.maximum(0,slack)/np.maximum(lq,1e-200)),1)
                G=step*(D+(1-step)*qr)/128
                return np.stack([mass*G,mass,mass*(G<=1e-12),mass*np.maximum(0,-G),
                                 np.maximum(mass-pi,0),np.maximum(mass-pi,0)*G],axis=-1)
            ref=score(pi)
            for b,x in enumerate(designs):
                actual=x[rr,ii,y[i][:,:,None],jj]
                diff=score(actual)-ref
                if b<2:assert np.max(abs(diff[:,:,:,1]-diff[:,:,:,4]))<1e-11
                vals[b]+=diff.sum((0,1,2))/R
    digest=hashlib.sha256(h[:,:24].astype('<i2').tobytes()).hexdigest()
    return [[ph,*job,row.main,R,offset,digest,name,*v] for name,v in zip(['PairSafe','PairC','PairFree'],vals)]
if __name__=='__main__':
    import sys
    tasks=[(ph,k) for ph in sys.argv[1:] for k in range(len(panel(ph)[0]))]
    with ProcessPoolExecutor(7) as pp:
        rows=[r for v in pp.map(unit,tasks,chunksize=3) for r in v]
    a=pd.DataFrame(rows,columns=['panel',*idx,'gate','paths','offset','block_hash','arm','delta','release_delta','bad_delta','harm_delta','excess','residual'])
    a.to_csv('pairs14.csv.gz',index=False)

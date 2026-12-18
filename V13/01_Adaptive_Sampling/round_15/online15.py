"""Carry_IPW. The only target-label input is a single-item callback."""
from dataclasses import dataclass
import numpy as np
from decision import geometry,law,GRID
from policy import design
from value15 import scores
from forecast import design as item_features
from prepare import local,DESIGNS,STAKES
from apply import select
@dataclass(frozen=True)
class Plan:
    gate:str
    params:tuple
    data:tuple
def plan(F,C,model,kind,gate,forecast,historical,mu):
    if gate=='Keep':return Plan(gate,(),())
    name,eta,low,(fr,cut)=GRID[int(gate[1:])]
    delta,q,b=geometry(F,C)
    w,rho=law(b,q,name)
    _,u0,arms,lr=design(F,C,w,eta,rho,low,forecast,historical)
    (u,s),(v,t),temp=arms['Strong']
    s,t=scores('Carry',q,w,mu,low,s,t,historical)
    if kind!='up' or model not in ('ET','RF'):temp=0.
    return Plan(gate,(low,fr,cut,temp),(delta,w,q,lr,u,s,v,t))
def from_models(F,C,model,kind,router,item_est,class_est):
    gate=select(router,F,C,model,kind)
    if gate=='Keep':return Plan(gate,(),())
    name,eta,_,_=GRID[int(gate[1:])]
    state=item_est.predict(local(F,C,model,kind))
    mu=geometry(F,C)[2]*state[:,0]
    history=state[:,2+2*DESIGNS.index(name)+STAKES.index(eta)]
    X=item_features(F,C,model,kind)
    pr=np.maximum(1e-5,class_est.predict(X.reshape(-1,X.shape[-1])).reshape(F.shape))
    return plan(F,C,model,kind,gate,pr/pr.sum(1,keepdims=True),history,mu)
def conditional(p,query,clocks):
    left=np.arange(128)
    if p.gate=='Keep':return [],left,0.,0.
    low,fr,cut,temp=p.params
    delta,w,q,lr,u,s,v,t=p.data
    rem=np.array(clocks,float,copy=True)
    if rem.shape!=(128,) or not (np.isfinite(rem)&(rem>=0)).all():raise ValueError('clocks')
    futility=[];asked=[];obs=[];mass=[];lognum=0.;odds=0.
    for j in range(1,25):
        a=1/(1+np.exp(-np.clip(temp*odds,-30,30)))
        U=v+a*(u-v)
        rate=w[left]*np.exp(t[left]+a*(s[left]-t[left]))
        prob=.95*rate/rate.sum()+.05*w[left]/w[left].sum()
        pos=(rem[left]/prob).argmin()
        i=int(left[pos])
        rem[left]=np.maximum(0.,rem[left]-(rem[i]/prob[pos])*prob)
        mass.append(U[left].sum())
        y=query(i)
        if not isinstance(y,(int,np.integer)) or not 0<=y<delta.shape[1]:raise ValueError('class')
        asked.append(i)
        odds+=lr[i,y]
        obs.append(delta[i,y])
        lognum+=np.log((U[i]+obs[-1])/prob[pos])
        futility.append(obs[-1]/(prob[pos]*w[left].sum()))
        left=np.delete(left,pos)
        if j not in (4,8,12,16,24):continue
        A=np.array(mass)+np.cumsum(obs[::-1])[::-1]
        if np.any(A<=0):raise ArithmeticError('wealth domain')
        L=(1/A).sum()
        Q=q[left].sum()
        m=lognum-np.log(A).sum()+(1-low)*L*Q-max(np.log(100.),-1-np.log(.0064*L))-1e-10
        if m>=0 or j==24:
            step=min(1.,low+max(0.,m)/(L*Q)) if Q>0 else 1.
            return asked,left,step,np.exp(min(0.,m))
        if j>=fr and np.mean(futility)<=cut:return asked,left,0.,0.
    raise AssertionError('missing terminal decision')
def audit(F,C,model,kind,router,item_est,class_est,query,rng):
    p=from_models(F,C,model,kind,router,item_est,class_est)
    asked,left,step,prob=conditional(p,query,rng.exponential(size=128))
    if rng.random()>=prob:step=0.
    return dict(gate=p.gate,queried=asked,remaining=left,step=step,
                probabilities=F[left]+step*(C[left]-F[left]))

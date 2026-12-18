"""Predictable design with tempered label feedback. No target labels in design()."""
import numpy as np,pandas as pd,ctypes as ct,hashlib,json,sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from pair_eval import prep,get,idx,panel,geometry,forecasts,settings
from sequential import ARR
HERE=Path(__file__).parent
engine=ct.CDLL(str(HERE/'posterior_core.so')).audit
engine.argtypes=[ct.c_int,ct.c_int,ARR,ARR,ARR,ARR,np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')]
engine.restype=ct.c_int
def target(delta,r,b,u0,q,low):
    U=np.column_stack([b[:,None]*np.array([1.02,1.08,1.18,1.4,1.8,2.5,4]),u0])
    G=np.exp((np.log(U[:,:,None]+delta[:,None,:])*r[:,None,:]).sum(2))
    B=U-(1-low)*q[:,None]
    assert (B>0).all()
    l=1.
    for _ in range(32):
        ii=(np.arange(128),(G-l*B).argmax(1))
        l2=G[ii].sum()/B[ii].sum()
        if abs(l2-l)<1e-12:break
        l=l2
    assert abs((G-l2*B).max(1).sum())<1e-9*B[ii].sum()
    return U[ii]
def normalized(p):
    p=p+1e-5
    return p/p.sum(1,keepdims=True)
def design(F,C,w,eta,rho,low,estimate,history):
    delta,q,b=geometry(F,C)
    u0=w/eta+rho*q
    sharp=normalized(C**2)
    soft=normalized(np.sqrt(C))
    # Posterior compares a strong-challenger model and the cross-fitted reference.
    alt=normalized(.85*sharp+.15*estimate)
    ref=normalized(estimate)
    cand=target(delta,alt,b,u0,q,low)
    def arm(mix,r,prior=0.):
        u=u0+mix*(cand-u0)
        z=(r*np.log((u[:,None]+delta)/(u0[:,None]+delta))).sum(1)+prior*history
        return u,z
    a0=arm(0.,ref,.25)
    m=arm(.35,alt,.25)
    h=arm(.65,alt,.25)
    e=arm(.15,ref,.25)
    const=lambda r:(u0,.25*(np.log((u0[:,None]+delta)/(w[:,None]/eta))*r).sum(1))
    # Both active and fallback rates share a small historical tilt.
    arms={'Posterior':(m,a0,.5),'Strong':(h,a0,.5),'Fixed':(m,a0,0.),
          'Empirical':(e,a0,-1.),'Soft':(const(soft),a0,-1.),'RawC':(const(C),a0,-1.),
          'Learned':(a0,a0,-1.),'UniformCoin':((u0,0*w),(u0,0*w),-1.)}
    return q,u0,arms,np.log(alt/ref)
def trial(d,x,cl,params):
    z=np.zeros((len(cl),8));h=np.full((len(z),24),-1,np.int32)
    rc=engine(len(z),24,np.vstack([d,x]),cl,np.asarray(params,float),z,h)
    assert rc==0 and np.isfinite(z).all(),rc
    return z,h
def choose_design(arms,chosen,u0):
    a,b,t=arms[chosen]
    return {'Selected':(a,b,t),'BetOnly':((a[0],0*u0),(b[0],0*u0),t),
            'DrawOnly':((u0,a[1]),(u0,b[1]),t),'Frozen':(a,b,0.),'FrozenBet':((a[0],0*u0),(b[0],0*u0),0.),'FrozenDraw':((u0,a[1]),(u0,b[1]),0.),
            'UniformCoin':arms['UniformCoin'],'Learned':arms['Learned']}
def unit(arg):
    ph,k,choice=arg
    R,offset=settings(ph)
    row,data,clock=prep(ph,k,'main',R,offset)
    job=tuple(row[c] for c in idx)
    names=['Posterior','Strong','Fixed','Empirical','Soft','RawC','Learned','UniformCoin'] if not choice else ['Selected','BetOnly','DrawOnly','Frozen','UniformCoin','Learned']
    if data is not None:
        F,C,y,_=get(job,True)
        (d,q,w,pred,mu,_),(eta,rho,low,fr,cut)=data
        q,u0,arms,logratio=design(F,C,w,eta,rho,low,forecasts(ph)[str(k)],pred)
        # Likelihood ratio is revealed at precisely the same time as d[pick].
        outcomes=logratio[np.arange(128),y]
        if choice:arms=choose_design(arms,choice,u0)
    if ph=='openml' and not (row.model in ('ET','RF') and row.kind=='up'):
        names=[{'BetOnly':'FrozenBet','DrawOnly':'FrozenDraw'}.get(n,n) for n in names]
    if ph in ('legacy','new','extra','validation'):names.remove('UniformCoin')
    out=[];memo={}
    for tag in names:
        if data is not None:
            (u,s),(v,t),live=arms[tag]
            key=(u.tobytes(),s.tobytes(),v.tobytes(),t.tobytes(),live)
            if key not in memo:
                memo[key]=trial(d,[q,w,u0,u,s,v,t,mu,outcomes],clock,[low,fr,cut,.95,1.,live,0.,0])
            z,h=memo[key]
        else:
            z=np.zeros((R,8));h=np.full((R,24),-1,np.int32)
        if tag==names[0]:orig=h
        digest=hashlib.sha256(h.astype('<i2').tobytes()).hexdigest()
        T,g,rel,bad,harm,kl,*_=z.mean(0)
        union=((orig>=0)|(h>=0)).sum()
        overlap=((h==orig)&(orig>=0)).sum()/union if union else np.nan
        out.append([ph,*job,row.main,R,offset,tag,T,g,rel,bad,harm,kl,T*.03/128,g-T*.03/128,
                    digest,overlap,(z[:,1]-z[:,0]*.03/128).std(ddof=1)/np.sqrt(R)])
    return out
if __name__=='__main__':
    ph=sys.argv[1]
    choice=None if ph=='cal' else json.loads((HERE/'choice.json').read_text())['selected']
    with ProcessPoolExecutor(7) as pp:
        rows=[r for a in pp.map(unit,[(ph,i,choice) for i in range(len(panel(ph)[0]))],chunksize=3) for r in a]
    df=pd.DataFrame(rows,columns=['panel',*idx,'gate','reps','offset','arm','T','gain','release','bad','harm','kl','cost','net','hash','overlap','mcse'])
    df.to_csv(ph+'14.csv.gz',index=False)
    if ph=='cal':
        x=df.groupby(['task','arm']).net.mean().unstack()
        y=x.sub(x.UniformCoin,axis=0)
        y.to_csv(HERE/'calibration.csv')
        score=((y.sum()-y)/5).min()
        win=score[['Posterior','Strong']].idxmax()
        (HERE/'choice.json').write_text(json.dumps(dict(selected=win,worst_leave_one_out=score.to_dict()),indent=2))
        print(y.mean(),win)

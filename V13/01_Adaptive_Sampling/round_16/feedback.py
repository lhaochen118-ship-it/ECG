"""Exploratory scenario-average static allocation, shrinkage, and a clairvoyant upper bound."""
from state import *
from pathlib import Path
import pandas as pd,time,hashlib
from concurrent.futures import ProcessPoolExecutor
from summarize import stat,columns
def cell(path):
    task,model,kind,k=path.stem.split('_')
    with np.load(path) as a:F,C,y,seed=a['F'],a['C'],a['label'],int(a['seed'])
    seed+=160101
    d,q,w=geometry(F,C)
    R=256
    clock=np.random.default_rng(seed).exponential(size=(R,len(w)))
    obs=np.argsort(clock/w,axis=1)[:,:15]
    sharp=C**2/(C**2).sum(1,keepdims=True)
    rng=np.random.default_rng(seed+180001)
    then=time.perf_counter()
    leaves=[]
    # This allocation has no access to any purchased label.
    for prob in [F,.5*(F+C),C,sharp]:
        cdf=np.cumsum(.99*prob+.01/F.shape[1],axis=1)
        fake=(rng.random(obs.shape+(1,))>cdf[obs]).sum(2)
        leaves.append(state(F,C,obs,fake)[6])
    merged=[np.concatenate(a,axis=2) for a in zip(*[v[1:] for v in leaves])]
    merged[-1]/=len(leaves)
    rem=np.sort(np.argsort(clock/w,axis=1)[:,15:],axis=1)
    pi=w[rem]/w[rem].sum(1,keepdims=True)
    prior,cert=solve(pi,leaves[0][0],*merged)
    elapsed=time.perf_counter()-then
    # From here on the common final action sees the real prefix.
    same,pp,_,_,_,_,leaf,(B,num,H)=state(F,C,obs,y[obs])
    assert np.array_equal(rem,same) and np.allclose(pp,pi)
    Q,A,l,m,P=leaf
    # Reconstruct rates for a new convex mixture only. Reference scores come from disk.
    x,_=solve(pi,Q,A,l,m,P)
    dy=d[rem,y[rem]];total=dy.sum(1)
    Dnew=total[:,None]-dy
    ix=np.arange(R)[:,None],np.arange(rem.shape[1])[None,:],y[rem]
    A,l,m=A[ix],l[ix],m[ix]
    truth=num-np.log(B+total[:,None]).sum(1)
    Z=np.exp(truth[:,None])*(1+.9*dy/w[rem])/(1+.9*total[:,None]/H[:,None])
    # Optimistic ceiling only. Never dispatch this action.
    _,oracle=solve(pi,Q,(Q+Dnew)[:,:,None],l[:,:,None],m[:,:,None],np.ones(Q.shape+(1,)))
    extra=[]
    residue=clock[np.arange(R)[:,None],rem]-(clock[np.arange(R),obs[:,-1]]/w[obs[:,-1]])[:,None]*w[rem]
    nominal=(residue/pi).argmin(1)
    for tag,r in [('Scenario',prior),('Shrink',.75*x+.25)]:
        s,c=release(r,Q,A,l,m)
        gain=s*(Dnew+(1-s)*Q)/128
        assert np.all((gain>0)|(Z/r>=100*c-1e-9))
        assert np.all(c*np.maximum(-gain,0)<=.00005*Z/r+1e-10)
        p=pi*r;last=(residue/p).argmin(1)
        history=np.c_[obs,rem[np.arange(R),last]]
        net=(p*c*gain).sum(1)-.03*16/128
        extra.append([task,model,kind,int(k),seed,tag,net.mean(),(p*c*(gain<=1e-12)).sum(1).mean(),
                      (p*c*np.maximum(-gain,0)).sum(1).mean(),(p*c).sum(1).mean(),(nominal==last).mean(),
                      hashlib.sha256(history.astype('<i2').tobytes()).hexdigest(),elapsed,
                      (oracle[:,1]+oracle[:,2]).mean()/128-.03*16/128,cert[:,2].mean()/128])
    return extra
def report(x):
    z=pd.read_csv('paired.csv.gz')
    assert len(x)==1800 and not x.duplicated(['task','model','regime','split','arm']).any()
    ix=['task','model','regime','split','seed']
    y=pd.concat([x,z]).pivot(index=ix,columns='arm',values='net')
    assert len(y)==900 and not y.isna().any().any()
    y['Ceiling']=x[x.arm=='Scenario'].set_index(ix).ceiling
    assert (y.Ceiling+1e-9>=y.Adaptive).all()
    t=y.groupby('task').mean()
    t.to_csv(D/'ablation_by_task.csv')
    pairs=[('Adaptive','Scenario'),('Shrink','Static'),('Shrink','Adaptive'),('Scenario','Static'),('Ceiling','Adaptive')]
    tab=pd.DataFrame([stat('ucr',a,b,t[a]-t[b]) for a,b in pairs],columns=columns)
    tab.to_csv(D/'ablation.csv',index=False)
    print(tab.to_string(index=False))
if __name__=='__main__':
    with ProcessPoolExecutor(8) as pp:
        df=pd.DataFrame([a for rows in pp.map(cell,sorted(Path('packs/test').glob('*.npz'))) for a in rows],
                         columns='task model regime split seed arm net bad harm release overlap hash scenario_seconds ceiling scenario_gap'.split())
    df.to_csv('feedback.csv.gz',index=False)
    report(df)

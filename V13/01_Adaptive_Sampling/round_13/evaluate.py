"""Conditional integration of the last draw and coin, one row per paired cell."""
import hashlib,time,sys
from terminal import prep,idx,paths,BASELINE,proposal,get,geometry,N,np,panel,pd,res
from flow import actions,design,kl
from concurrent.futures import ProcessPoolExecutor
from transfer import transfer
ARMS=['UniformCoin','Flow','Strict','Static']
COLS=['gain','harm','release','bad','excess','residual','tv','kl','common','cap_bound']
def score(p,pi,margin,LQ,low,qr,D,ref,exact=False):
    mass,s=actions(pi,p,margin,LQ,low)
    if exact:mass=np.where(margin>=np.log(p/pi),p,0.)
    gain=s*(D+(1-s)*qr)/N
    excess=np.maximum(mass-pi,0.)
    g=mass*gain
    residual=excess*gain
    common=np.minimum(mass,pi)*gain-ref
    assert np.abs((g-ref-common-residual).sum(1)).max()<1e-11
    vals=[g,mass*np.maximum(-gain,0),mass,mass*(gain<=1e-12),excess,residual,
          .5*abs(p-pi),p*np.log(p/pi),common,np.maximum(0,pi*np.expm1(np.minimum(margin,np.log(4))))]
    return np.array([x.sum() for x in vals]),g
def unit(args):
    ph,i,T,R,offset=args
    start=time.monotonic()
    row,data,clock=prep(ph,i,'main',R,offset)
    job=tuple(row[k] for k in idx)
    z,h=paths(data,clock,BASELINE)
    reach=z[:,0]>=T
    r=reach.sum()
    early=z[~reach]
    base=np.zeros(len(COLS))
    base[:4]=[early[:,2].sum(),np.maximum(-early[:,2],0).sum(),(early[:,1]>0).sum(),
              ((early[:,1]>0)&(early[:,2]<=1e-12)).sum()]
    keys=ARMS+(['V11','DeadCap','PreserveRelease'] if ph=='extra' else [])
    results={name:base.copy() for name in keys}
    history=np.where(np.arange(T-1)[None,:]<z[:,0,None],h[:,:T-1],-1)
    assert (np.diff(np.sort(history),axis=1)[np.sort(history)[:,:-1]>=0]>0).all()
    digest=hashlib.sha256(history.astype('<i2').tobytes()).hexdigest()
    if r:
        F,C,y,_=get(job,True)
        delta,q,b=geometry(F,C)
        (d,_,w,*_), (eta,rho,low,*_)=data
        a=history[reach]
        mask=np.ones((r,N),bool)
        mask[np.arange(r)[:,None],a]=False
        u=np.nonzero(mask)[1].reshape(r,N+1-T)
        pi,dead,m,A,num,Q,_=proposal(delta,q,w,eta,rho,low,a,u,d[a])
        full=m if low==1 else proposal(delta,q,w,eta,rho,1.,a,u,d[a])[2]
        proposals=design(pi,m,C[u],full)
        if ph=='extra':proposals.update(V11=pi,DeadCap=dead,PreserveRelease=transfer(pi,dead,m,m))
        # Only now open outcomes for counterfactual integration.
        margin=np.take_along_axis(m,y[u][:,:,None],axis=2)[:,:,0]
        qr=np.maximum(Q[:,None]-q[u],0.)
        D=d[u].sum(1,keepdims=True)-d[u]
        L=sum(1/(a0[:,None]+d[u]) for a0 in A.T)
        ref=0.
        for name,p in proposals.items():
            v,g=score(p,pi,margin,L*qr,low,qr,D,ref,name not in ARMS)
            if name=='UniformCoin':
                ref=g
                v[8]=0
            if name in ('Flow','Strict'):
                assert v[2]>=results['UniformCoin'][2]-base[2]-1e-9
                assert abs(v[2]-results['UniformCoin'][2]+base[2]-v[4])<1e-8
                if name=='Strict':assert abs(v[8])<1e-9
            results[name]+=v
    labels=np.minimum(z[:,0],T).mean()
    return [[ph,*job,T,offset,R,row.main,digest,r,name,labels,*list(v/R),labels*.03/N,
             (v[0]-labels*.03*R/N)/R,time.monotonic()-start] for name,v in results.items()]
def batch(phases,budgets,R,name):
    tasks=[(ph,i,t,R,131313 if ph=='extra' else 120120) for ph in phases
           for i in range(len(panel(ph)[0])) for t in budgets]
    with ProcessPoolExecutor(7) as pp:
        rows=[r for x in pp.map(unit,tasks,chunksize=3) for r in x]
    a=pd.DataFrame(rows,columns=['panel',*idx,'budget','offset','paths','gate','prefix_hash','reach','arm','T',
                    *COLS,'cost','net','cell_seconds'])
    assert np.isfinite(a.select_dtypes('number')).all().all()
    a.to_csv(name+'.csv.gz',index=False,float_format='%.15g')
    return a
if __name__=='__main__':
    batch(sys.argv[1].split(','),list(map(int,sys.argv[2].split(','))),256,sys.argv[3])

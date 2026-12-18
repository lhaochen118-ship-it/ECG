from policy import *
from concurrent.futures import ProcessPoolExecutor
import pandas as pd,hashlib,time,sys
def cell(arg):
    path,R,t,temp,fee,offset=arg
    task,model,kind,k=path.stem.split('_')
    with np.load(path) as a:F,C,y,seed=[a[n] for n in ('F','C','label','seed')]
    seed=int(seed)+offset
    d,q,w=geometry(F,C)
    clock=np.random.default_rng(seed).exponential(size=(R,len(w)))
    obs=np.argsort(clock/w,axis=1)[:,:t]
    then=time.perf_counter()
    rem,pi,x,values,stopval,(s0,c0),(Q,A,l,m,P),(B,num,H)=plan(F,C,obs,y[obs],temp=temp)
    elapsed=time.perf_counter()-then
    # Only the offline scorer can access remaining labels.
    dy=d[rem,y[rem]]
    mass=H/.9
    D0=dy.sum(1);Q0=q[rem].sum(1)
    after=D0[:,None]-dy
    ix=np.arange(R)[:,None],np.arange(rem.shape[1])[None,:],y[rem]
    A,l,m=A[ix],l[ix],m[ix]
    full=num-np.log(B+D0[:,None]).sum(1)
    truth=full[:,None]+np.log1p(.9*dy/w[rem])-np.log1p(D0/mass)[:,None]
    def check(Z,s,c,g):
        live=c>0
        assert not np.any(live&(g<=0)&(Z<100*c-1e-8))
        assert np.all(c*np.maximum(-g,0)<=.00005*Z+1e-10)
    def pack(g,c):
        return np.stack([g*c,c,c*(g<=1e-12),c*np.maximum(-g,0)],axis=-1)
    gain=s0*(D0+(1-s0)*Q0)/128
    check(np.exp(full),s0,c0,gain)
    immediate=pack(gain,c0)
    def score(r,classic=False):
        if classic:
            margin=m-.25*l-np.log(r)
            s=np.minimum(1,.25+np.maximum(margin,0)/np.maximum(l,1e-100))
            c=np.exp(np.minimum(0,margin))
        else:s,c=release(r,Q,A,l,m)
        g=s*(after+(1-s)*Q)/128
        check(np.exp(truth)/r,s,c,g)
        return (pack(g,c)*(pi*r)[:,:,None]).sum(1)
    base=score(1.)
    active=score(x)
    # Exact integration over the last race and release coin.
    def actual(r,step):
        pick=rem[np.arange(R),np.argmin((clock[np.arange(R)[:,None],rem]-
           (clock[np.arange(R),obs[:,-1]]/w[obs[:,-1]])[:,None]*w[rem])/(pi*r),axis=1)]
        return np.where(step,pick,-1)
    fixed=actual(1.,True)
    rows=[]
    for arm,metrics,buy,r in [
        ('Static',base,True,1.),('Adaptive',active,True,x),
        ('StopStatic',base,values[:,0]-fee>stopval,1.),
        ('StopAdaptive',active,values[:,1]-fee>stopval,x),
        ('Now',immediate,False,1.),('LegacyStep',score(1.,True),True,1.)]:
        buy=np.broadcast_to(buy,(R,))
        gain,rel,bad,harm=np.where(buy[:,None],metrics,immediate).T
        labels=t+buy.astype(float)
        cost=fee*labels/128
        net=gain-cost
        last=actual(r,buy)
        overlap=(fixed==last).mean()
        history=np.c_[obs,last].astype('<i2')
        digest=hashlib.sha256(history.tobytes()).hexdigest()
        if arm=='Static':ref=net
        rows.append([task,model,kind,int(k),seed,R,t,arm,labels.mean(),cost.mean(),gain.mean(),net.mean(),rel.mean(),
                    bad.mean(),harm.mean(),buy.mean(),overlap,(net-ref).std(ddof=1)/np.sqrt(R),digest,elapsed,
                    ((values[:,1]-values[:,0])/128).mean(),values[:,2].mean()/128,
                    np.minimum(pi,pi*x).sum(1).mean(),np.mean((values[:,1]-stopval-fee)/128)])
    return rows
def run(ph,out,R,t=23,temp=.5,offset=160101,fee=.03):
    assert not Path(out).exists()
    files=sorted(Path('packs',ph).glob('*.npz'))
    assert len(files)==(1920 if ph=='dev' else 900)
    with ProcessPoolExecutor(8) as pp:
        a=pd.DataFrame([r for x in pp.map(cell,[(p,R,t,temp,fee,offset) for p in files],chunksize=3) for r in x],
          columns='task model regime split seed paths prefix arm T cost gain net release bad harm buy overlap mcse hash seconds forecast_delta gap common_mass margin'.split())
    a['batch']='top128';a['K']=1;a['gate']='fixed_prefix'
    a.to_csv(out,index=False)
    print(ph,len(a),a.groupby('arm')[['net','buy','overlap','bad','harm','forecast_delta','gap']].mean().to_string())
if __name__=='__main__':run(sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]))

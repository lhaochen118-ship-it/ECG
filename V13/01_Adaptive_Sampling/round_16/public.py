"""Public, label-blind acquisition scores. Same action after the last label."""
from state import *
from summarize import stat,columns
from concurrent.futures import ProcessPoolExecutor
import pandas as pd,hashlib,time
def cell(path):
    task,model,kind,k=path.stem.split('_')
    with np.load(path) as a:F,C,y,seed=a['F'],a['C'],a['label'],int(a['seed'])
    seed+=160101
    R=256
    d,q,w=geometry(F,C)
    clock=np.random.default_rng(seed).exponential(size=(R,128))
    seq=np.argsort(clock/w,axis=1);obs=seq[:,:15];rem=np.sort(seq[:,15:],axis=1)
    pi=w[rem]/w[rem].sum(1,keepdims=True)
    # Scores fixed before labels. Normalization depends on remaining ids only.
    ratio=q[rem]/np.maximum(1e-12,(q[rem]*pi).sum(1,keepdims=True))
    def normalize(z):return .05+.95*z/(z*pi).sum(1,keepdims=True)
    laws={'Preserve':normalize(np.exp(-.12*np.minimum(5,ratio))),
          'Reverse':normalize(np.exp(.12*np.minimum(5,ratio))),
          'Mild':normalize(np.exp(-.03*np.minimum(5,ratio)))}
    left,_,_,_,_,_,leaf,(B,num,H)=state(F,C,obs,y[obs])
    assert np.array_equal(left,rem)
    Q,A,l,m,P=leaf;dy=d[rem,y[rem]];D0=dy.sum(1)
    ix=np.arange(R)[:,None],np.arange(113)[None,:],y[rem]
    A,l,m=A[ix],l[ix],m[ix]
    Z=np.exp(num-np.log(B+D0[:,None]).sum(1))[:,None]*(1+.9*dy/w[rem])/(1+.9*D0[:,None]/H[:,None])
    residual=clock[np.arange(R)[:,None],rem]-(clock[np.arange(R),obs[:,-1]]/w[obs[:,-1]])[:,None]*w[rem]
    out=[]
    for tag,r in laws.items():
        s,c=release(r,Q,A,l,m)
        g=s*(D0[:,None]-dy+(1-s)*Q)/128
        assert np.all((g>0)|(c*100<=Z/r+1e-8)) and np.all(c*np.maximum(-g,0)<=.00005*Z/r+1e-10)
        p=pi*r
        assert r.min()>=.05 and r.max()<=4
        j=(residual/p).argmin(1)
        history=np.c_[obs,rem[np.arange(R),j]]
        f=lambda v:(p*c*v).sum(1).mean()
        out.append([task,model,kind,int(k),seed,tag,f(g)-.03*16/128,f(g<=1e-12),f(np.maximum(0,-g)),f(1),
                   (j==np.argmin(residual/pi,axis=1)).mean(),hashlib.sha256(history.astype('<i2').tobytes()).hexdigest()])
    return out
if __name__=='__main__':
    with ProcessPoolExecutor(8) as pp:
        df=pd.DataFrame([a for v in pp.map(cell,sorted(Path('packs/test').glob('*.npz')),chunksize=3) for a in v],
            columns='task model regime split seed arm net bad harm release overlap hash'.split())
    df.to_csv('public.csv.gz',index=False)
    old=pd.read_csv('paired.csv.gz')
    x=pd.concat([old,df])
    assert not x.duplicated(['task','model','regime','split','arm']).any()
    out=[]
    for name,sub in [('all',x),('trees_lr',x[x.model!='MLP']),('MLP',x[x.model=='MLP']),('peer',x[x.regime=='peer']),('up',x[x.regime=='up'])]:
        z=sub.pivot_table(index='task',columns='arm',values='net')
        for ref in ['Static','Mild','Preserve','Reverse']:
            out.append(stat(name,'Adaptive',ref,z.Adaptive-z[ref]))
        out.append(stat(name,'Preserve','Static',z.Preserve-z.Static))
    tab=pd.DataFrame(out,columns=columns)
    tab.to_csv(D/'public_contrasts.csv',index=False)
    print(tab.query('panel=="all" or ref=="Static" and arm=="Adaptive"').to_string(index=False))

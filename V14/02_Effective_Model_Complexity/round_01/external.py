"""PMLB panel. Read and group raw features, isolate training caches from V13."""
from experiment import execute,save,fields,cols
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import pandas as pd,numpy as np,hashlib,os,json,warnings,time
import generate as gen
from run import score as full_grid
from routes import route,features,MODELS
from types import SimpleNamespace
D=Path(os.environ['ROOT'])
cache=D/'pmlb_cache'
cache.mkdir(exist_ok=True)
(cache/'pools').mkdir(exist_ok=True)
checks={p.split('.')[0]:h for h,p in (s.split() for s in Path('pmlb.sha256').read_text().splitlines())}
def read(name):
    p=D/'fresh'/(name+'.tsv.gz')
    assert hashlib.sha256(p.read_bytes()).hexdigest()==checks[name]
    a=pd.read_csv(p,sep='\t')
    y,levels=pd.factorize(a.pop('target'),sort=True)
    assert min(y)>=0
    X=a.to_numpy(float)
    assert not np.isinf(X).any()
    g=np.unique(np.nan_to_num(X,nan=-1e30),axis=0,return_inverse=True)[1].reshape(-1)
    return X,y,g

def fit(name):
    gen.ROOT=cache
    gen.ALL=[None]*100+list(checks)
    gen.extra=read
    X,y,g=read(name)
    rec=dict(task=name,groups=len(np.unique(g)),rows=len(g),splits=[],classes=sorted(pd.read_csv(D/'fresh'/(name+'.tsv.gz'),sep='\t').target.unique().tolist()))
    for j in (0,1):
        s=20271217+1000*gen.ALL.index(name)+j
        H,A,U=gen.indices(g,np.random.default_rng(s))
        z=np.unique(g[np.setdiff1d(A,H)])
        np.random.default_rng(s+1111).shuffle(z)
        P=A[np.isin(g[A],z[:len(set(g[H]))])]
        assert not set(g[H])&set(g[P]) and not set(g[A])&set(g[U])
        assert len(set(g[P]))==len(set(g[H]))
        rec['splits'].append(dict(seed=s,n_eval=len(U),digest=hashlib.sha256(np.concatenate([g,H,P,A,U]).astype('<i8').tobytes()).hexdigest()))
        if len(U)<128 or min(len(set(y[k])) for k in (H,P,A))<2:
            rec['excluded']='too few eval rows or training classes'
            return rec
    with warnings.catch_warnings(record=True) as warn:
        warnings.simplefilter('always')
        for j in (0,1):
            if not all((cache/'pools'/f'{name}_{k}_{j}.npz').exists() for k in ('up','peer')):
                gen.generate((name,j))
    rec['warnings']=sorted(set(str(w.message)[:160] for w in warn))
    return rec

def readpool(name,k,j):
    p=cache/'pools'/f'{name}_{k}_{j}.npz'
    with np.load(p) as f:
        assert len(set(f['chosen'][:128]))==128
        return f['F'],f['C'],f['y'],int(f['seed'])

def run(arg):
    r=SimpleNamespace(**arg)
    pack=readpool(r.task,r.kind,r.split)
    rows,m=execute(r,pack)
    extra,_=execute(r,pack,retry=True)
    rows.extend(extra)
    F,C,y,s=pack
    clk=np.random.default_rng(s+8391).exponential(size=(r.draws,128))
    # First occurrence of these baselines on the new tasks.
    check={}
    if r.pricePred>0:
        check=full_grid(F[r.inc,:128],C[:,:128],y[:128],r.key,clk)
    controls=[]
    for tag in ['Full','Grid']:
        a=check.get(tag,np.zeros((r.draws,9))).mean(0)
        controls.append([*[arg[k] for k in fields],tag,*a])
    return rows,m,controls

if __name__=='__main__':
    start=time.time()
    with ProcessPoolExecutor(8) as pool:
        records=list(pool.map(fit,checks))
        Path('external_inputs.json').write_text(json.dumps(records,indent=1))
        jobs=[]
        X=[]
        with open('prediction_hashes.sha256','w') as o:
            for item in records:
                if 'excluded' in item:continue
                name=item['task']
                for kind in ('peer','up'):
                    for j in (0,1):
                        F,C,y,s=readpool(name,kind,j)
                        p=cache/'pools'/f'{name}_{kind}_{j}.npz'
                        print(hashlib.sha256(p.read_bytes()).hexdigest(),p.name,file=o)
                        for i,b in enumerate(MODELS):
                            jobs.append(['external',name,kind,j,'top',100,i])
                            X.append(features(F[i,:128],C[:,:128].mean(0),b,kind))
        plan=pd.DataFrame(jobs,columns=fields)
        plan['key'],plan['pricePred']=route(X)
        plan['draws']=32
        plan.to_csv('external_plan.csv',index=False)
        print('PMLB fit',len(jobs),round(time.time()-start,2),flush=True)
        if os.getenv('FIT_ONLY')!='1':
            parts=list(pool.map(run,plan.to_dict('records')))
            save(pd.DataFrame([x for r,m,c in parts for x in r],columns=cols),'external_paired.csv.gz')
            save(pd.DataFrame([m for r,m,c in parts]),'external_meta.csv.gz')
            save(pd.DataFrame([x for r,m,c in parts for x in c],columns=fields+'arm net gain T release bad harm mass margin gap'.split()),'external_controls.csv.gz')
            print('PMLB done',round(time.time()-start,2))

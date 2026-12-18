"""Offline prediction shards. No policy tuning or policy scores on workers."""
import os, sys, json, hashlib, io, zipfile, platform
from pathlib import Path
for var in ('MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[var]='1'
import numpy as np, pandas as pd, sklearn
from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

SHARDS=[[15,27,45,78,110,161,193,225,329,519,529,563],[159,327],[372,544],[471,545],[602,350]]
DROP={15:['Sample_code_number'],110:['Sequence_Name'],193:['CLASS'],350:['ID'],471:['stab'],519:['time']}
@lru_cache(None)
def load(i):
    if Path(f"data{i}.npz").exists():
        with np.load(f"data{i}.npz") as f:return f["X"],f["y"],f["g"],str(f["digest"])
    raw=Path(f'{i}.csv').read_bytes()
    a=pd.read_csv(io.BytesIO(raw),na_values=['?'],skipinitialspace=True)
    y=pd.factorize(a.iloc[:,-1],sort=True)[0]
    assert y.min()==0
    X=pd.get_dummies(a.iloc[:,:-1].drop(columns=DROP.get(i,[])),dummy_na=True).to_numpy(float)
    if len(y)>4096:
        ix=np.random.default_rng(13000+i).permutation(len(y))[:4096]
        X,y=X[ix],y[ix]
    g=np.unique(np.nan_to_num(X,nan=-1e100),axis=0,return_inverse=True)[1].reshape(-1)
    return X,y,g,hashlib.sha256(raw).hexdigest()
def fit_job(arg):
    i,j,m,*uniform=arg
    X,y,g,_=load(i)
    seed=13000000+100*i+j
    r=np.random.default_rng(seed).permutation(g.max()+1)[g]
    n=g.max()+1
    H,U,T=np.where(r<n//8)[0],np.where(r>=n//2)[0],np.where(r<n//2)[0]
    rem=np.setdiff1d(T,H)
    ids=np.random.default_rng(seed+1111).permutation(np.unique(g[rem]))[:n//8]
    P=rem[np.isin(g[rem],ids)]
    assert len(U)>=128 and not set(g[T])&set(g[U]) and not set(g[P])&set(g[H])
    assert len(set(g[P]))==len(set(g[H]))
    def fit(train):
        est=(make_pipeline(SimpleImputer(),StandardScaler(),LogisticRegression(max_iter=1500))
             if m=='LR' else make_pipeline(SimpleImputer(),(ExtraTreesClassifier if m=='ET' else RandomForestClassifier)(
                n_estimators=96,min_samples_leaf=2,random_state=seed,n_jobs=1)))
        est.fit(X[train],y[train])
        a=np.zeros((len(U),y.max()+1))
        a[:,est.classes_]=est.predict_proba(X[U])
        assert np.allclose(a.sum(1),1)
        return a
    f=fit(H)
    out=[]
    for kind,train in [('up',T),('peer',P)]:
        c=fit(train)
        if uniform and uniform[0]:
            top=np.random.default_rng(seed+4402).choice(len(U),128,replace=False)
        else:top=np.argsort(-((c-f)**2).sum(1),kind="stable")[:128]
        buf=io.BytesIO()
        np.savez_compressed(buf,F=f[top],C=c[top],label=y[U[top]],seed=seed,chosen=U[top],H=H,train=train)
        out.append((f'uci{i}_{m}_{kind}_{j}.npz',buf.getvalue()))
    return out
if __name__=='__main__':
    group=int(sys.argv[1])
    if sys.argv[2:]==["validation"]:
        from validation_data import SHARDS
    ids=SHARDS[group]
    meta=dict(python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,
              sklearn=sklearn.__version__,hashes={i:load(i)[3] for i in ids})
    out=Path(os.environ['RV1_OUT'])/f'panel{group}.zip'
    with ProcessPoolExecutor(4) as pp,zipfile.ZipFile(out,'w') as z:
        z.writestr(f'meta{group}.json',json.dumps(meta))
        for rows in pp.map(fit_job,[(i,j,m) for i in ids for j in range(10) for m in ['ET','RF','LR']]):
            for k,v in rows:z.writestr(k,v)

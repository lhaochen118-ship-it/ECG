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

@lru_cache(None)
def load(i):
    with np.load(f"data{i}.npz") as f:return f["X"],f["y"],f["g"],str(f["digest"])
def fit_job(arg):
    i,j,m,*uniform=arg
    X,y,g,_=load(i)
    seed=13000000+100*i+j
    r=np.random.default_rng(seed).permutation(g.max()+1)[g]
    n=g.max()+1
    if i in (1471,492):
        r=np.r_[np.random.default_rng(seed).permutation(n//2),np.arange(n//2,n)][g]
    H,U,T=np.where(r<n//8)[0],np.where(r>=n//2)[0],np.where(r<n//2)[0]
    rem=np.setdiff1d(T,H)
    ids=np.random.default_rng(seed+1111).permutation(np.unique(g[rem]))[:n//8]
    P=rem[np.isin(g[rem],ids)]
    assert len(U)>=128 and not set(g[T])&set(g[U]) and not set(g[P])&set(g[H])
    assert len(set(g[P]))==len(set(g[H]))
    def fit(train):
        if len(set(y[train]))==1:
            return np.eye(y.max()+1)[np.full(len(U),y[train[0]])]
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

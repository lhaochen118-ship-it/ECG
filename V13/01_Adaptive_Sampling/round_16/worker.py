import os,sys
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[key]='1'
import json,io,zipfile,sklearn,numpy as np,hashlib,warnings
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.neural_network import MLPClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from functools import lru_cache
source=json.loads(Path(__file__).with_name('sources.json').read_text())
@lru_cache(None)
def load(name):
    src=Path(name+'.npz')
    assert hashlib.sha256(src.read_bytes()).hexdigest()==source['data'][name]['digest']
    return dict(np.load(src))
def job(arg):
    name,m,k=arg
    seed=16000000+100*list(source['data']).index(name)+k
    data=load(name)
    X,y,g,T=[data[a] for a in ('X','y','g','T')]
    n=g.max()+1
    order=np.random.default_rng(seed).permutation(n)[g]
    H=np.where(order<n//4)[0];P=np.where((order>=n//4)&(order<2*(n//4)))[0]
    assert not set(g[H])&set(g[P])
    def fit(ids):
        p=np.zeros((len(T),len(source['data'][name]['classes'])))
        if len(set(y[ids]))==1:
            p[:,y[ids[0]]]=1
            return p,0
        est={'ET':ExtraTreesClassifier(n_estimators=96,min_samples_leaf=2,n_jobs=1,random_state=seed),
             'LR':LogisticRegression(max_iter=1200),
             'MLP':MLPClassifier((64,32),solver='lbfgs',alpha=.1,random_state=seed,max_iter=300)}[m]
        with warnings.catch_warnings(record=True) as w:
            pipe=make_pipeline(StandardScaler(),est).fit(X[ids],y[ids])
            p[:,est.classes_]=pipe.predict_proba(T)
        assert np.allclose(p.sum(1),1)
        return p,len(w)
    f,w=fit(H)
    out=[]
    for kind,train in [('peer',P),('up',np.arange(len(X)))]:
        c,v=fit(train)
        ii=np.argsort(-((f-c)**2).sum(1),kind='stable')[:128]
        b=io.BytesIO()
        np.savez_compressed(b,F=f[ii],C=c[ii],label=data['v'][ii],chosen=ii,H=H,train=train,seed=seed,warnings=w+v)
        out.append((f'{name}_{m}_{kind}_{k}.npz',b.getvalue()))
    return out
if __name__=='__main__':
    j=int(sys.argv[1])
    args=[(name,m,k) for name in source['groups'][j] for m in ('ET','LR','MLP') for k in range(6)]
    with zipfile.ZipFile(Path(os.environ['RV1_OUT'])/f'pool{j}.zip','w') as z,ProcessPoolExecutor(4) as pp:
        z.writestr('meta.json',json.dumps([np.__version__,sklearn.__version__]))
        for rows in pp.map(job,args):
            for name,b in rows:z.writestr(name,b)

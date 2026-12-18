"""Cross-fitted class probabilities for finite-batch betting."""
import numpy as np
from pathlib import Path
from prepare import get,geometry
from study import panel,idx
from sklearn.ensemble import ExtraTreesRegressor
from concurrent.futures import ProcessPoolExecutor
def design(F,C,model,kind):
    d,q,b=geometry(F,C)
    def broad(a):return np.broadcast_to(a[:,None],d.shape)
    def const(x):return np.full_like(d,x)
    return np.stack([F,C,C-F,F+C,d/b[:,None],broad(q/b),broad(b),broad(C.max(1)),
        broad(F.max(1)),broad((F.argmax(1)==C.argmax(1)).astype(float)),
        const(kind=='up'),const(model=='LR'),const(model=='ET'),const(q.mean()),const(F.shape[1])],axis=-1)
def examples(row):
    job=tuple(row[k] for k in idx)
    F,C,y,_=get(job,True)
    X=design(F,C,job[1],job[2])
    return X.reshape(-1,X.shape[-1]),np.eye(C.shape[1])[y].ravel()
def fit(exclude):
    import joblib
    rows=panel('cal')[0]
    X,Y=zip(*(examples(row) for _,row in rows.iterrows() if row.task!=exclude))
    model=ExtraTreesRegressor(n_estimators=40,min_samples_leaf=90,max_features=.8,random_state=4403,n_jobs=1)
    model.fit(np.vstack(X),np.concatenate(Y))
    joblib.dump(model,Path('models')/f'{exclude}.joblib')
def predict(ph):
    import joblib
    rows=panel(ph)[0]
    groups=rows.groupby('task') if ph=='cal' else [('all',rows)]
    out={}
    for task,group in groups:
        m=joblib.load(f'models/{task}.joblib')
        for k in range(0,len(group),60):
            fs=[];xs=[]
            for i,row in group.iloc[k:k+60].iterrows():
                job=tuple(row[c] for c in idx)
                F,C=get(job)
                X=design(F,C,job[1],job[2])
                xs.append(X.reshape(-1,X.shape[-1]))
                fs.append((str(i),C))
            y=m.predict(np.vstack(xs));at=0
            for n,c in fs:
                p=np.maximum(1e-5,y[at:at+c.size].reshape(c.shape));at+=c.size
                out[n]=p/p.sum(1,keepdims=True)
            assert at==len(y)
    np.savez(f'models/{ph}.npz',**out)
if __name__=='__main__':
    import sys
    if sys.argv[1]=='fit':
        Path('models').mkdir(exist_ok=True)
        with ProcessPoolExecutor(6) as pp:list(pp.map(fit,[*panel('cal')[0].task.unique(),'all']))
        predict('cal')
    else:
        with ProcessPoolExecutor(3) as pp:list(pp.map(predict,sys.argv[1:]))

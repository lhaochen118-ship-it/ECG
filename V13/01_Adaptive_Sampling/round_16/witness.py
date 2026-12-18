"""Certified conditional adaptivity gap, using no true labels from the pools."""
from policy import *
import pandas as pd,hashlib
def probe(file):
    with np.load(file) as a:F,C,seed=a['F'],a['C'],int(a['seed'])
    d,q,w=geometry(F,C)
    rng=np.random.default_rng(163901+seed)
    ids=np.argsort(rng.exponential(size=128)/w)[:15]
    y=np.argmax(C[ids],axis=1)
    K=C.shape[1]
    obs=np.tile(ids,(K,1))
    yy=np.tile(y,(K,1));yy[:,-1]=np.arange(K)
    rem,pi,x,val,stop,action,leaf,old=plan(F,C,obs,yy)
    Q,A,l,m,P=leaf
    assert np.max(abs(pi-pi[0]))<1e-12 and np.all(rem==rem[0])
    # Synthetic experiment: final prefix label uniform. The class forecasts
    # for the last acquisition and the action solver may use that label in both arms.
    flatten=lambda z:z.transpose(1,0,2).reshape(1,len(pi[0]),-1)
    _,stat=solve(pi[:1],Q[:1],flatten(A),flatten(l),flatten(m),flatten(P)/K)
    lower=(val[:,1].mean()-stat[0,1]-stat[0,2])/128
    upper=((val[:,1]+val[:,2]).mean()-stat[0,1])/128
    return file.stem,lower,upper,int(lower>1e-10),hashlib.sha256(ids.astype('<i2').tobytes()).hexdigest()
if __name__=='__main__':
    # Restrict witness computation to problems with at most 10 classes.
    files=sorted(Path('packs/dev').glob('*_up_0.npz'))
    df=pd.DataFrame([probe(f) for f in files if np.load(f)['C'].shape[1]<=10],
                    columns=['case','lower','upper','strict','prefix_hash'])
    assert df.upper.min()>=-1e-10
    print(len(df),df.strict.sum(),df.loc[df.lower.idxmax()].to_dict())
    df.to_csv(D/'witness.csv',index=False)

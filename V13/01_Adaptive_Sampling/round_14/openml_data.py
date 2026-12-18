"""Frozen source md5, release id, preparation and actual matrix digest per task."""
import pandas as pd,numpy as np,hashlib,json
from scipy.io.arff import loadarff
from pathlib import Path
ids=[37,151,182,188,458,1049,1050,1053,1067,1475,1487,1489,23381,40499,40982,40983,40994,41027,41143,41146]
def prep(i):
    raw=Path(str(i)+'.arff')
    d=json.load(open(str(i)+'.json'))
    assert hashlib.md5(raw.read_bytes()).hexdigest()==d['md5_checksum']
    table,metadata=loadarff(raw)
    a=pd.DataFrame(table)
    target=d['default_target_attribute']
    a=a.loc[~a[target].isin([b'?', '?']) & a[target].notna()]
    n={1475:768,40499:1024,41143:1024,182:1536,1487:1024}.get(i,2048)
    if len(a)>n:a=a.iloc[np.random.default_rng(14400+i).permutation(len(a))[:n]]
    y,labels=pd.factorize(a.pop(target),sort=True)
    if i==188:a=a.drop(columns=['Map_Ref','PMCno'])
    for c in a.select_dtypes(include='object'):
        a[c]=a[c].map(lambda x:x.decode() if x!=b'?' else np.nan)
    X=pd.get_dummies(a,dummy_na=True).to_numpy(float)
    g=np.unique(np.nan_to_num(X,nan=-1e100),axis=0,return_inverse=True)[1]
    assert g.max()>=255 and y.min()==0
    sha=hashlib.sha256(raw.read_bytes()).hexdigest()
    f=Path(f'data{i}.npz')
    np.savez_compressed(f,X=X,y=y,g=g,digest=sha)
    print(i,d['name'],X.shape,len(labels),f.stat().st_size,flush=True)
    return dict(source=d['url'],name=d['name'],target=target,md5=d['md5_checksum'],sha256=sha,shape=list(X.shape),
                classes=[x.decode() if isinstance(x,bytes) else str(x) for x in labels],
                matrix_hash=hashlib.sha256(f.read_bytes()).hexdigest())
if __name__=='__main__':
    data={i:prep(i) for i in ids}
    sizes=[0]*5
    groups=[[] for _ in sizes]
    for i in sorted(ids,key=lambda h:-Path(f'data{h}.npz').stat().st_size):
        j=sizes.index(min(sizes))
        groups[j].append(i)
        sizes[j]+=Path(f'data{i}.npz').stat().st_size
    print(sizes)
    Path(__file__).with_name('external.json').write_text(json.dumps(dict(shards=groups,data=data),indent=2))

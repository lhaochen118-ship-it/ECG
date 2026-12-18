"""Holdout source whitelist and deterministic public transformations."""
from pathlib import Path
import json,numpy as np,pandas as pd,hashlib
from scipy.io.arff import loadarff
from concurrent.futures import ProcessPoolExecutor
IDS=[1063,1485,40668,40979,41144,41145,6332,1464,41156,41164,40985,40978,41066,1471,1476,41158,189,342,445,492]
HERE=Path(__file__).parent
def prep(i):
    rng=np.random.default_rng(15000+i)
    group=None
    if i<1000:
        raw=Path('fresh')/f'{i}.csv'
        url=f'https://archive.ics.uci.edu/static/public/{i}/data.csv'
        a=pd.read_csv(raw)
        name={189:'telemonitoring',342:'mouse',445:'absence',492:'traffic'}[i]
        if i==189:
            group=a.pop('subject#')
            target='total_UPDRS>=25'
            a[target]=(a.pop('total_UPDRS')>=25).astype(int)
            a=a.drop(columns=['motor_UPDRS','test_time'])
        elif i==342:
            group=a.pop('MouseID').str.split('_').str[0]
            target='class'
            a=a.drop(columns=['Genotype','Treatment','Behavior'])
        elif i==445:
            group=a.pop('ID')
            target='hours>4'
            a[target]=(a.pop('Absenteeism time in hours')>4).astype(int)
            a=a.drop(columns=['Reason for absence','Disciplinary failure'])
        else:
            a=a.sort_values('date_time').drop_duplicates('date_time')
            dt=pd.to_datetime(a.pop('date_time'))
            a['hour']=dt.dt.hour
            a['weekday']=dt.dt.dayofweek
            target='traffic>=4000'
            a[target]=(a.pop('traffic_volume')>=4000).astype(int)
    else:
        raw=Path('ext')/f'{i}.arff'
        d=json.loads(raw.with_suffix('.json').read_text())
        assert d['md5_checksum']==hashlib.md5(raw.read_bytes()).hexdigest()
        name,url,target=d['name'],d['url'],d['default_target_attribute']
        a=pd.DataFrame(loadarff(raw)[0])
        if i==6332:a=a.iloc[:,4:].copy()
        for col in a.select_dtypes(include='object'):
            a[col]=a[col].map(lambda x:x.decode().strip() if x.strip() not in [b'?',b''] else np.nan)
    a=a.dropna(subset=[target])
    limit=720 if i==1476 else 1024 if a.shape[1]>80 else 2048
    if len(a)>limit:
        a=a.iloc[np.sort(rng.choice(len(a),limit,replace=False))]
    y,cl=pd.factorize(a.pop(target),sort=True)
    keep=list(a.columns)
    if len(keep)>128:
        keep=list(a.columns[np.sort(rng.choice(len(keep),96,replace=False))])
    X=pd.get_dummies(a[keep],dummy_na=True).to_numpy(float)
    unique=np.nan_to_num(X,nan=-1e100)
    if group is not None:
        g=pd.factorize(group.loc[a.index],sort=True)[0]
    elif i in [1471,492]:
        ix=np.sort(np.unique(unique,axis=0,return_index=True)[1])
        X,y=X[ix],y[ix]
        g=np.arange(len(y))
    else:g=np.unique(unique,axis=0,return_inverse=True)[1].reshape(-1)
    assert y.min()==0 and min(g)==0 and len(cl)>=2
    sha=hashlib.sha256(raw.read_bytes()).hexdigest()
    file=Path(f'ext15/data{i}.npz')
    np.savez_compressed(file,X=X,y=y,g=g,digest=sha)
    print(i,name,X.shape,len(cl),len(set(g)),file.stat().st_size,flush=True)
    return dict(url=url,name=name,target=target,columns=keep,labels=[str(x) for x in cl],raw_sha256=sha,
        matrix_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),rows=len(y),groups=int(max(g)+1))
if __name__=='__main__':
    with ProcessPoolExecutor(4) as p:data=dict(zip(IDS,p.map(prep,IDS)))
    sizes=[0]*8;shards=[[] for _ in sizes]
    for i in sorted(IDS,key=lambda k:-Path(f'ext15/data{k}.npz').stat().st_size):
        j=sizes.index(min(sizes))
        sizes[j]+=Path(f'ext15/data{i}.npz').stat().st_size
        shards[j].append(i)
    print(sizes,shards)
    (HERE/'external15.json').write_text(json.dumps(dict(shards=shards,data=data),indent=1))

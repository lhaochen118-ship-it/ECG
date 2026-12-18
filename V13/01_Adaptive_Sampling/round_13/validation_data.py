"""Extensions to pools13 for the independent policy panel."""
from pathlib import Path
import pandas as pd, numpy as np, hashlib
from pools13 import load
SHARDS=[[1,12,70,96,212,294,373],[22,162,165,468,601],[107,292,158],[148,320,697,222],[365]]
def convert(i):
    f=Path(f'{i}.csv')
    a=pd.read_csv(f,na_values=['?'],skipinitialspace=True)
    if i in [12,70,96,292]:a['target']=a.pop(a.columns[0])
    if i==365:a=a.sample(n=1024,random_state=13365)
    if i==373:a=a.iloc[:,1:13].assign(target=a.cannabis)
    if i==294:a["PE"]=(a.PE>=450).astype(int)
    if i==601:a=a.iloc[:,2:9]
    if i==468:a=a.drop(columns=["PageValues"])
    if i==1:a['Rings']=(a.Rings>=10).astype(int)
    if i==70:a=a.drop(columns=['ID'])
    if i==162:a['area']=(a.area>0).astype(int)
    if i==165:a[a.columns[-1]]=(a.iloc[:,-1]>=35).astype(int)
    if i==222:a=a.drop(columns=['duration'])
    if i==320:
        a=a.drop(columns=['G1','G2'])
        a['G3']=(a.G3>=10).astype(int)
    a.to_csv(f.name+'.clean',index=False)
    import tempfile,os,shutil
    wd=Path.cwd()
    with tempfile.TemporaryDirectory() as d:
        shutil.copy(f.name+'.clean',Path(d)/f.name)
        os.chdir(d)
        load.cache_clear()
        X,y,g,_=load(i)
        os.chdir(wd)
    np.savez_compressed(f'data{i}.npz',X=X,y=y,g=g,digest=hashlib.sha256(f.read_bytes()).hexdigest())
    print(i,X.shape,len(set(y)),len(set(g)))
if __name__=='__main__':
    for group in SHARDS:
        for i in group:convert(i)


"""Reuse the audited V13 split and fitting routine, with an independent uniform batch."""
import os,sys,io,zipfile,json,platform
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"round_13"))
from pools13 import SHARDS as A, load, fit_job, np, sklearn,pd,ProcessPoolExecutor
from validation_data import SHARDS as B
def group_plan(i):
    if i<10:return (A+B)[i]
    return json.loads(Path(__file__).with_name('external.json').read_text())['shards'][i-10]
if __name__=='__main__':
    j=int(sys.argv[1])
    group=group_plan(j)
    meta=dict(python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,sklearn=sklearn.__version__,
              hashes={i:load(i)[3] for i in group})
    with ProcessPoolExecutor(4) as pp,zipfile.ZipFile(Path(os.environ['RV1_OUT'])/f'pool{j}.zip','w') as z:
        z.writestr('meta.json',json.dumps(meta))
        for rows in pp.map(fit_job,[(i,k,m,j<10) for i in group for k in range(10) for m in ['ET','RF','LR']]):
            for name,payload in rows:z.writestr(name,payload)

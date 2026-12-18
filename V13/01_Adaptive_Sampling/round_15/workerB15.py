"""Offline holdout worker. No policy evaluation."""
import sys,os,json,platform,zipfile
from pathlib import Path
from fit15 import load,fit_job,np,sklearn,pd,ProcessPoolExecutor
def group_plan(i):
    return json.loads(Path(__file__).with_name('externalB15.json').read_text())['shards'][i]
if __name__=='__main__':
    j=int(sys.argv[1])
    group=group_plan(j)
    meta=dict(python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,sklearn=sklearn.__version__,
              hashes={i:load(i)[3] for i in group})
    with ProcessPoolExecutor(4) as pp,zipfile.ZipFile(Path(os.environ['RV1_OUT'])/f'pool{j}.zip','w') as z:
        z.writestr('meta.json',json.dumps(meta))
        for rows in pp.map(fit_job,[(i,k,m,False) for i in group for k in range(10) for m in ['ET','RF','LR']]):
            for name,payload in rows:z.writestr(name,payload)

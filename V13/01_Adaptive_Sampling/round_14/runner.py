"""Use repository kpush CPU jobs and aliases. Private offline kernels only."""
from pathlib import Path
import os,sys,json,shutil,subprocess
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'research_v1/ops'))
import kpush as k
from pool_worker import group_plan
k.BUNDLE_DIRS=()
k.sys.executable=shutil.which('kaggle')
def inputs(j):
    prev=HERE.parent/'round_13'
    folder='fresh' if j<5 else ('freshB' if j<10 else 'ext')
    files=[HERE/'pool_worker.py',prev/'pools13.py',prev/'validation_data.py']
    if j>=10:files.append(HERE/'external.json')
    return list(map(str,files+[Path(folder)/f'data{i}.npz' for i in group_plan(j)]))
def run(first,last,action):
    for j in range(first,last):
        user=('e01' if j<5 else ('e02' if j<10 else 'e03'))
        slug=f'as14-dec18-{j}'
        dest=Path('as14')/str(j)
        if action=='push':
            files=inputs(j)
            assert len(k.bundle(files))<k.SCRIPT_LIMIT-3500
            assert k.push(user,slug,str((HERE/'pool_worker.py').relative_to(ROOT)),data=files,args=[str(j)])
        elif action=='pull':
            if (dest/'out'/f'pool{j}.zip').is_file():continue
            status=k.status(user,slug)
            print(j,status,flush=True)
            if status=='COMPLETE':
                rc,result=k.kg(user,'kernels','output',k.accounts()[user]['user']+'/ecg-'+slug,
                          '-p',str(dest),'--file-pattern','.*pool.*zip','-q',timeout=300)
                print(j,rc,flush=True)
        elif action=='test':
            import numpy as np
            from pools13 import fit_job
            assert len(k.bundle(inputs(j)))<k.SCRIPT_LIMIT-3500
            cwd=os.getcwd()
            os.chdir('fresh' if j<5 else ('freshB' if j<10 else 'ext'))
            for i in group_plan(j):
                fit_job((i,0,'LR',j<10))
            os.chdir(cwd)
if __name__=='__main__':run(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])

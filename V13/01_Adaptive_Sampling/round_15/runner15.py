"""Use repository kpush CPU jobs and aliases. Private offline kernels only."""
from pathlib import Path
import os,sys,json,shutil,subprocess
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'research_v1/ops'))
import kpush as k
from worker15 import group_plan
k.BUNDLE_DIRS=()
k.sys.executable=shutil.which('kaggle')
def inputs(j):
    folder='ext15'
    files=[HERE/'worker15.py',HERE/'fit15.py',HERE/'external15.json']
    return list(map(str,files+[Path(folder)/f'data{i}.npz' for i in group_plan(j)]))
def run(first,last,action):
    for j in range(first,last):
        user=('e01' if j<5 else 'e02')
        slug=f'as15-dec18-{j}'
        dest=Path('as15')/str(j)
        if action=='push':
            files=inputs(j)
            assert len(k.bundle(files))<k.SCRIPT_LIMIT-3500
            assert k.push(user,slug,str((HERE/'worker15.py').relative_to(ROOT)),data=files,args=[str(j)])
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
            from fit15 import fit_job
            assert len(k.bundle(inputs(j)))<k.SCRIPT_LIMIT-3500
            cwd=os.getcwd()
            os.chdir('ext15')
            for i in group_plan(j):
                fit_job((i,0,'LR',False))
            os.chdir(cwd)
if __name__=='__main__':run(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])

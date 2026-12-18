"""Use repository kpush CPU jobs and aliases. Private offline kernels only."""
from pathlib import Path
import os,sys,json,shutil,subprocess
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'research_v1/ops'))
import kpush as k
from worker import source,job
def group_plan(j):return source['groups'][j]
k.BUNDLE_DIRS=()
k.sys.executable=shutil.which('kaggle')
def inputs(j):
    folder='pool16'
    files=[HERE/'worker.py',HERE/'sources.json']
    return list(map(str,files+[Path(folder)/f'{i}.npz' for i in group_plan(j)]))
def run(first,last,action):
    for j in range(first,last):
        user=('e01' if j<5 else 'e02')
        slug=f'as16-dec18-{j}'
        dest=Path('as16')/str(j)
        if action=='push':
            files=inputs(j)
            assert len(k.bundle(files))<k.SCRIPT_LIMIT-3500
            assert k.push(user,slug,str((HERE/'worker.py').relative_to(ROOT)),data=files,args=[str(j)])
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
            
            assert len(k.bundle(inputs(j)))<k.SCRIPT_LIMIT-3500
            cwd=os.getcwd()
            os.chdir('pool16')
            for i in group_plan(j):
                job((i,'LR',0))
            os.chdir(cwd)
if __name__=='__main__':run(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])

"""Verify separate Kaggle predictions against the input and group manifests."""
import sys,zipfile,json,hashlib,io
from pathlib import Path
import prepare as v
from pool_worker import group_plan
import numpy as np
here=Path(__file__).parent
def ingest(ph):
    ext=ph=='openml'
    name='om' if ext else 'rand'
    tasks=[]
    meta={}
    hashes={}
    for j in (range(10,15) if ext else range(10)):
        with zipfile.ZipFile(f'as14/{j}/out/pool{j}.zip') as z:
            ids=group_plan(j)
            meta[j]=json.loads(z.read('meta.json'))
            assert len(z.namelist())==1+60*len(ids)
            for i in ids:
                tasks.append(name+str(i))
                folder='fresh' if j<5 else ('freshB' if j<10 else 'ext')
                data=np.load(f'{folder}/data{i}.npz')
                y,g=data['y'],data['g']
                assert meta[j]['hashes'][str(i)]==str(data['digest'])
                for job in v.jobs([f'uci{i}']):
                    fn='%s_%s_%s_%s.npz'%job
                    raw=z.read(fn)
                    f=fn.replace('uci',name)
                    pred=np.load(io.BytesIO(raw))
                    F,C=pred['F'],pred['C']
                    seed=int(pred['seed'])
                    I,H,T=pred['chosen'],pred['H'],pred['train']
                    assert np.array_equal(pred['label'],y[I]) and len(set(I))==128
                    assert not set(g[I])&(set(g[H])|set(g[T]))
                    if job[2]=='peer':
                        assert not set(g[H])&set(g[T]) and len(set(g[H]))==len(set(g[T]))
                    else:assert set(H)<=set(T)
                    if not ext:
                        order=np.random.default_rng(seed).permutation(g.max()+1)[g]
                        U=np.flatnonzero(order>=(g.max()+1)//2)
                        assert np.array_equal(I,U[np.random.default_rng(seed+4402).choice(len(U),128,replace=False)])
                    assert F.shape==C.shape==(128,int(y.max()+1))
                    v.geometry(F,C)
                    (v.ROOT/'pools'/f).write_bytes(raw)
                    hashes[f]=hashlib.sha256(raw).hexdigest()
    assert len(set(tasks))==len(tasks)==(20 if ext else 40)
    v.PANELS[ph]=tasks
    v.prepare(ph)
    for f in [f'routes_{ph}.csv',f'scores_{ph}.npy']:
        hashes[f]=hashlib.sha256((v.res/f).read_bytes()).hexdigest()
    (here/(ph+'_inputs.json')).write_text(json.dumps(dict(shards=meta,hashes=hashes),indent=1))
if __name__=='__main__':ingest(sys.argv[1])

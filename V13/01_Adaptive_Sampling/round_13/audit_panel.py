"""Independent post-training integrity checks. Labels are opened in the scorer only."""
import hashlib,sys,json
import numpy as np
from pathlib import Path
from pools import ROOT
def audit(meta,input_dir):
    data=json.loads(Path(meta).read_text())
    jobs=data['predictions']
    assert len(jobs)==1200
    total=0
    for j in range(5):
        for i,sha in data[str(j)]['hashes'].items():
            assert hashlib.sha256((Path(input_dir)/(i+'.csv')).read_bytes()).hexdigest()==sha
            with np.load(Path(input_dir)/('data'+i+'.npz')) as x:
                y,g=x['y'],x['g']
            for name,digest in jobs.items():
                if not name.startswith(f'uci{i}_'):continue
                path=ROOT/'pools'/name
                assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
                with np.load(path) as z:
                    H,T,I=z['H'],z['train'],z['chosen']
                    assert len(np.unique(I))==128
                    assert not set(g[I])&set(g[H]) and not set(g[I])&set(g[T])
                    if '_peer_' in name:
                        assert not set(g[H])&set(g[T]) and len(set(g[H]))==len(set(g[T]))
                    else:assert set(H)<=set(T)
                    assert np.array_equal(z['label'],y[I])
                    F,C=z['F'],z['C']
                    assert len(F)==len(C)==128
                    for p in [F,C]:
                        assert p.shape[1]==max(y)+1 and p.min()>=0 and np.max(abs(p.sum(1)-1))<1e-10
                    eye=np.eye(F.shape[1])[y[I]]
                    true=.5*(((F-eye)**2).sum(1)-((C-eye)**2).sum(1))
                    d=.5*(F**2-C**2).sum(1)+(C-F)[np.arange(128),y[I]]
                    assert np.max(abs(d-true))<1e-12
                    total+=1
    assert total==1200
    print(meta,total,'pools checked')
if __name__=='__main__':audit(*sys.argv[1:])

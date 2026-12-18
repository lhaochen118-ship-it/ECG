from pathlib import Path
import numpy as np,hashlib,zipfile,io,json
D=Path(__file__).resolve().parent
def collect(phase):
    dest=Path('packs')/phase;dest.mkdir(parents=True,exist_ok=True)
    hashes={}
    if phase=='dev':
        panels=[('as15','hold',8),('as15b','freshom',5)]
    else:panels=[('as16','',6)]
    warn=0;versions=[]
    for root,prefix,num in panels:
        if prefix:check=json.loads((D.parent/'round_15'/(prefix+'_inputs.json')).read_text())['hashes']
        for i in range(num):
            with zipfile.ZipFile(f'{root}/{i}/out/pool{i}.zip') as z:
                if not prefix:versions.append(json.loads(z.read('meta.json')))
                for fn in z.namelist():
                    if not fn.endswith('.npz'):continue
                    raw=z.read(fn)
                    key=fn.replace('uci',prefix)
                    code=hashlib.sha256(raw).hexdigest()
                    assert key not in hashes
                    hashes[key]=code
                    if prefix:assert check[key]==code
                    x=np.load(io.BytesIO(raw))
                    if not prefix:
                        data=np.load('pool16/'+fn.split('_')[0]+'.npz')
                        assert np.array_equal(x['label'],data['v'][x['chosen']])
                        g=data['g']
                        if '_peer_' in fn:
                            assert not set(g[x['H']])&set(g[x['train']])
                            assert len(set(g[x['H']]))==len(set(g[x['train']]))
                        assert not set(map(bytes,data['X']))&set(map(bytes,data['T']))
                        warn+=int(x['warnings'])
                    assert len(set(x['chosen']))==128 and np.max(np.diff(((x['C']-x['F'])**2).sum(1)))<1e-10
                    (dest/key).write_bytes(raw)
    print(phase,len(hashes),warn,flush=True)
    assert len(hashes)==(1920 if phase=='dev' else 900)
    (D/(phase+'_hashes.json')).write_text(json.dumps(dict(hashes=hashes,warnings=warn,versions=versions),indent=1))
if __name__=='__main__':
    import sys
    collect(sys.argv[1])

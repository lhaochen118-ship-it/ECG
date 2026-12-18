"""Build the new panel cache from Kaggle predictions in a separate V12 scratch clone."""
from prepare import *
from pools13 import SHARDS
from pathlib import Path
import hashlib,zipfile
if __name__=='__main__':
    hashes={}
    for i,ids in enumerate(SHARDS):
        with zipfile.ZipFile(Path(sys.argv[1])/str(i)/'out'/f'panel{i}.zip') as z:
            meta=json.loads(z.read(f'meta{i}.json'))
            assert set(map(int,meta['hashes']))==set(ids)
            hashes[str(i)]=meta
            for job in jobs(['uci'+str(v) for v in ids]):
                f='%s_%s_%s_%s.npz'%job
                (ROOT/'pools'/f).write_bytes(z.read(f))
    PANELS['extra']=['uci'+str(v) for ids in SHARDS for v in ids]
    prepare('extra')
    hashes['predictions']={f.name:hashlib.sha256(f.read_bytes()).hexdigest()
        for f in sorted((ROOT/'pools').glob('uci*.npz'))}
    Path('panel.json').write_text(json.dumps(hashes,indent=1))

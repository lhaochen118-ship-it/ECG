"""Dau et al. The UCR Time Series Classification Archive (2018), official train/test."""
import pandas as pd,numpy as np,hashlib,json
from pathlib import Path
D=Path(__file__).parent
NAMES="""ChlorineConcentration Computers DistalPhalanxOutlineCorrect ECG5000 Earthquakes ElectricDevices EthanolLevel Fish FordA FreezerRegularTrain GunPointAgeSpan HandOutlines Haptics InlineSkate MedicalImages MixedShapesRegularTrain OSULeaf PowerCons SemgHandMovementCh2 StarLightCurves Strawberry SyntheticControl UWaveGestureLibraryX Wafer Yoga TwoPatterns""".split()
def data(i,name):
    root=Path('ucr/UCRArchive_2018')/name
    hashes=[];rows=[];rng=np.random.default_rng(161000+i)
    for part in ('TRAIN','TEST'):
        src=root/(name+'_'+part+'.tsv')
        hashes.append(hashlib.sha256(src.read_bytes()).hexdigest())
        z=pd.read_csv(src,sep='\t',header=None).values
        assert np.isfinite(z).all()
        X=np.column_stack([g.mean(1) for g in np.array_split(z[:,1:],min(48,z.shape[1]-1),axis=1)]).astype('<f4')
        rows.append((X,z[:,0]))
    (X,y),(T,v)=rows
    # Remove cross-split duplicates in the actual representation, without looking at labels.
    seen={a.tobytes() for a in X}
    ix=[k for k,a in enumerate(T) if a.tobytes() not in seen]
    if len(ix)<128: print(name,len(ix));return None
    j=rng.permutation(len(y))[:384];k=rng.permutation(ix)[:320]
    cls=np.unique(y)
    assert set(v)<=set(cls)
    X=X[j];T=T[k]
    g=np.unique(X,axis=0,return_inverse=True)[1].reshape(-1)
    assert g.max()>=30
    f=Path(f'pool16/{name}.npz')
    np.savez_compressed(f,X=X,y=np.searchsorted(cls,y[j]),T=T,v=np.searchsorted(cls,v[k]),g=g,train=j,test=k)
    return dict(raw=hashes,digest=hashlib.sha256(f.read_bytes()).hexdigest(),classes=cls.tolist(),train=len(j),test=len(k),groups=int(g.max()+1))
if __name__=='__main__':
    data16={name:data(i,name) for i,name in enumerate(NAMES)}
    NAMES=[n for n in NAMES if data16[n]];data16={n:data16[n] for n in NAMES}
    groups=[[] for _ in range(6)];sizes=[0]*6
    size=lambda n:Path(f'pool16/{n}.npz').stat().st_size
    for name in sorted(NAMES,key=lambda n:-size(n)):
        j=sizes.index(min(sizes));groups[j].append(name);sizes[j]+=size(name)
    print(sizes,groups)
    (D/'sources.json').write_text(json.dumps(dict(data=data16,groups=groups),indent=1))

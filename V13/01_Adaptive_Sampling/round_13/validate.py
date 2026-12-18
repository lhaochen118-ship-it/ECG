"""Independent 20-task evaluation, one frozen conditional policy."""
from retry import *
from evaluate import unit
import prepare
from validation_data import SHARDS
from pathlib import Path
import zipfile,json
def register(directory):
    meta={}
    jobs=[]
    for j,ids in enumerate(SHARDS):
        with zipfile.ZipFile(Path(directory)/str(j)/'out'/f'panel{j}.zip') as z:
            meta[j]=json.loads(z.read(f'meta{j}.json'))
            assert set(map(int,meta[j]['hashes']))==set(ids)
            for job in prepare.jobs(['uci'+str(i) for i in ids]):
                f='%s_%s_%s_%s.npz'%job
                payload=z.read(f)
                jobs.append([f,hashlib.sha256(payload).hexdigest()])
                (prepare.ROOT/'pools'/f).write_bytes(payload)
    meta['predictions']=dict(jobs)
    Path('validation_panel.json').write_text(json.dumps(meta,indent=1))
    prepare.PANELS['validation']=['uci'+str(i) for group in SHARDS for i in group]
    prepare.prepare('validation')
def evaluate_cell(i):
    args=('validation',i,'main',512,141414)
    row,data,clock=prep(*args)
    job=tuple(row[k] for k in idx)
    rows=[]
    for v in unit(('validation',i,24,512,141414)):
        if v[11] in ('UniformCoin','Flow'):
            rows.append([*v[:9],v[9],v[11],v[12],v[13],v[15],v[16],v[14],v[20],v[-3],v[-2],0.,0.])
    assert len(rows)==2
    sharp=row.model in ('ET','RF') and row.kind=='up'
    if data is not None:
        (d,q,w,pred,mu,vol),(eta,rho,low,fr,cut)=data
        F,C=get(job)
        u0=w/eta+rho*q
        if sharp:
            base=retry_inputs(F,C,w,mu,eta,rho,2)
            mix,bet,tilt=.6,.6,0.
        else:
            base=np.array([q,w,u0,u0,w*np.exp(pred),u0,w,mu])
            mix,bet,tilt=.25,0.,1.
    results={}
    for tag in ('Hybrid','BetOnly','DrawOnly'):
        if data is None:
            z=np.zeros((512,8))
            h=np.full((512,24),-1,np.int32)
        elif tag=='DrawOnly' and not sharp:
            z,h=results['Hybrid']
        else:
            params=[low,fr,cut,0 if tag=='BetOnly' else mix,0 if tag=='DrawOnly' else bet,0,tilt,0]
            z,h=simulate(d,base,clock,params,24)
        results[tag]=z,h
        t,g,rel,bad,harm,kl0,*_=z.mean(0)
        digest=hashlib.sha256(h.astype('<i2').tobytes()).hexdigest()
        ref=results['Hybrid'][1]
        overlap=((h==ref)&(ref>=0)).sum()/max(1,((h>=0)|(ref>=0)).sum())
        rows.append(['validation',*job,24,141414,512,row.main,digest,tag,t,g,rel,bad,harm,kl0,t*.03/N,g-t*.03/N,
                     (z[:,1]-z[:,0]*.03/N).std(ddof=1)/np.sqrt(512),overlap])
    return rows
if __name__=='__main__':
    if sys.argv[1]=='cache':register(sys.argv[2])
    else:
        with ProcessPoolExecutor(7) as pp:rows=[r for v in pp.map(evaluate_cell,range(1200),chunksize=3) for r in v]
        df=pd.DataFrame(rows,columns=['panel',*idx,'budget','offset','paths','gate','history_hash','arm','T',
            'gain','release','bad','harm','kl','cost','net','mcse','overlap_with_hybrid'])
        df.loc[df.arm.isin(['Flow','UniformCoin']),['mcse','overlap_with_hybrid']]=np.nan
        df.to_csv('validation.csv.gz',index=False)

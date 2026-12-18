"""Check the two locked comparisons and reconstruct cell records from immutable logs."""
from confirm15 import *
from final15 import cluster
import zipfile
def verify():
    audit={};paired=[]
    for phase,tag,ref,src,prefix in [('hold','Carry_IPW','SFBet','paired.csv.gz','as15'),
                ('freshom','LRGuard_Dual','Hybrid','pairedB.csv.gz','as15b')]:
        raw=pd.read_csv(src)
        x=compose(raw) if phase=='freshom' else raw
        inp=json.loads((D/(phase+'_inputs.json')).read_text())
        for j in inp['shards']:
            with zipfile.ZipFile(f'{prefix}/{j}/out/pool{j}.zip') as z:
                assert z.testzip() is None
                for f in z.namelist():
                    if f.endswith('.npz'):
                        assert hashlib.sha256(z.read(f)).hexdigest()==inp['hashes'][f.replace('uci',phase)]
        y=x[x.arm.isin([tag,ref])].copy()
        y['family']=y.task.map(cluster)
        y['batch']='disagreement128'
        y['K']=1
        y['path_range']='0-511'
        y['clock_seed']=y.seed+777777+y.offset
        y['gap']=y.net-y.groupby(idx).net.transform(lambda v:v.loc[y.loc[v.index,'arm']==ref].iloc[0])
        y['margin']=np.nan # not emitted by the trajectory kernel
        y=y.rename(columns={'kind':'regime','hash':'sequence_sha256'})
        paired.append(y)
        assert y.groupby(['task','arm']).size().eq(60).all()
        assert not y.duplicated(['task','model','regime','split','arm']).any()
        assert y.reps.eq(512).all() and y.groupby(['task','model','regime','split']).clock_seed.nunique().eq(1).all()
        assert y.loc[y.gate=='Keep',['T','cost','net','release','bad','harm']].eq(0).all().all()
        summary=y.groupby('arm')[['net','T','bad','harm']].mean()
        delta=summary.loc[tag]-summary.loc[ref]
        d=y.query('arm==@tag').groupby('task').gap.mean()
        m=pd.read_csv(D/'omissions.csv').query('panel==@phase').set_index('task')
        assert np.allclose(d,m.loc[d.index,'delta'],atol=1e-12,rtol=0)
        assert delta.bad<=.0005 and delta.harm<=.00002
        audit[phase]=dict(cells=len(y)//2,delta=delta.to_dict(),seconds_raw_total=raw.seconds.sum(),
            win=int((d>1e-12).sum()),loss=int((d< -1e-12).sum()))
    pd.concat(paired).to_csv('paired_primary.csv.gz',index=False)
    return audit
def mixed():
    x=pd.concat([pd.read_csv(D/'mixture_tasks.csv'),pd.read_csv(D/'transfer_tasks.csv')])
    x=x[x.arm.isin(['SoftLR_Hard','Ref_None','Ref_Hard','SoftLR_None'])]
    assert not x.duplicated(['task','arm']).any() and x.task.nunique()==112 and len(x)==448
    cols=['net','T','release','bad','harm']
    x.groupby('arm')[cols].mean().to_csv(D/'all_top.csv')
    z=x.pivot(index='task',columns='arm',values='net')
    delta=z.SoftLR_Hard-z.Ref_None
    assert abs(delta.mean()-pd.read_csv(D/'transfer.csv').query('cohort=="all_top"').iloc[0].delta)<1e-12
    return dict(wins=int((delta>1e-12).sum()),loss=int((delta< -1e-12).sum()),above_zero=int((z.SoftLR_Hard>1e-12).sum()),net=float(z.SoftLR_Hard.mean()))
if __name__=='__main__':
    out=verify()
    out['exploratory']=mixed()
    print(json.dumps(out,indent=2))

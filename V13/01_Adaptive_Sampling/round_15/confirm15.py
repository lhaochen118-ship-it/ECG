from retry15 import predict
from value15 import *
from results import stats
def compose(a):
    est=pd.read_csv('gateB15.csv.gz').set_index(idx)
    g=est.raw
    base=a.query('arm=="Carry_IPW"').set_index(idx).sort_index()
    hybrid=a.query('arm=="Hybrid"').set_index(idx).sort_index()
    assert len(g)==len(base)==720 and set(g.index)==set(base.index)==set(hybrid.index)
    assert g.notna().all() and hybrid.gate.equals(base.gate)
    mask=base.index.get_level_values('model')=='LR'
    z=base.copy()
    z.loc[mask]=hybrid.loc[mask]
    z.arm='LRGuard'
    reject=(g.loc[z.index]<=0)&(z.q<=.03)
    new=z.copy()
    new.arm='LRGuard_Dual'
    new.loc[reject,'gate']='Keep'
    new.loc[reject,['net','gain','cost','T','release','bad','harm','kl']]=0.
    new.loc[reject,'hash']=hashlib.sha256(np.full((512,24),-1,'<i2').tobytes()).hexdigest()
    new.loc[reject,['overlap','paired_mcse']]=np.nan
    a=pd.concat([a,z.reset_index(),new.reset_index()],ignore_index=True)
    assert a.groupby(['task','arm']).size().eq(60).all() and not a.duplicated(idx+['arm']).any()
    assert np.max(abs(a.net-a.gain+a.cost))<1e-11
    return a
if __name__=='__main__':
    cfg=json.loads((D/'configB.json').read_text())
    run('freshom',cfg['simulate'],'pairedB.csv.gz')

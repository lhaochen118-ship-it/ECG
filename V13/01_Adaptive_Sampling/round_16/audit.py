from policy import D
import pandas as pd,numpy as np,json,hashlib
def run():
    a=pd.read_csv(D/'paired.csv.gz')
    keys=['task','model','regime','split','seed']
    cmp=pd.read_csv(D/'contrasts.csv')
    cfg=json.loads((D/'config.json').read_text())
    assert cfg['primary']==['Adaptive','Static'] and set(a.task)==set(json.loads((D/'sources.json').read_text())['data'])
    assert a.prefix.eq(15).all() and a.paths.eq(256).all()
    assert not a.duplicated(keys+['arm']).any() and len(a)==5400
    assert a.groupby(keys).size().eq(6).all() and a.groupby(['task','model','regime','arm']).size().eq(6).all()
    assert a['hash'].str.len().eq(64).all() and abs(a.cost-a['T']*.03/128).max()<1e-12
    assert a.gap.min()>=0 and a.forecast_delta.min()>=-1e-10
    summary=a.groupby('arm').mean(numeric_only=True)
    delta=summary.loc['Adaptive']-summary.loc['Static']
    z=a.pivot_table(index='task',columns='arm',values='net')
    d=z.Adaptive-z.Static
    primary=cmp.query('panel=="ucr" and arm=="Adaptive" and ref=="Static"').iloc[0]
    assert abs(d.mean()-primary.delta)<1e-12 and (d>1e-12).sum()==primary.win
    assert np.allclose(np.loadtxt(D/'leave_one_out.csv',delimiter=',',skiprows=1,usecols=(2,)),d.values)
    accepted=primary.low>0 and primary['median']>0 and delta.bad<=.0005 and delta.harm<=.00002
    extra=[]
    for ph in ['feedback','public']:
        df=pd.read_csv(D/(ph+'.csv.gz'))
        assert not df.duplicated(keys+['arm']).any()
        for arm,group in df.groupby('arm'):
            assert set(group.set_index(keys).index)==set(a.set_index(keys).index)
            extra.append(arm)
    assert len(extra)==5
    w=pd.read_csv(D/'witness.csv')
    tr=pd.read_csv(D/'tree.csv')
    assert np.all(w.upper>=w.lower-1e-10) and np.all(tr.adaptive_upper>=tr.adaptive-1e-10)
    out=dict(supported_mean=bool(accepted),practical_threshold=.03/128,exceeds_one_label=bool(primary.delta>.03/128),
       net_delta=float(delta.net),bad_delta=float(delta.bad),harm_delta=float(delta.harm),
       prefixes=256*900,auxiliary=extra,witnesses=[int(w.strict.sum()),len(w)],
       synthetic_tree=[int((tr.strict_lower>1e-7).sum()),len(tr)],solver_mean_gap=float(a.gap.mean()),
       plan_seconds_sum=float(a.seconds.sum()/6),online=json.loads((D/'online_checks.json').read_text()))
    print(out)
    (D/'audit.json').write_text(json.dumps(out,indent=1))
if __name__=='__main__':run()

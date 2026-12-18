from historical import compare
from policy import HERE,idx,pd,np
from summarize import family
def ci(y,cluster):
    rng=np.random.default_rng(437)
    a=y.groupby(cluster).agg(['sum','size'])
    ids=rng.integers(0,len(a),(50000,len(a)))
    return np.quantile(a['sum'].values[ids].sum(1)/a['size'].values[ids].sum(1),[.025,.975])
def fam(t):
    if t.startswith('om'):return 'software' if int(t[2:]) in [1049,1050,1053,1067] else t
    return family(t.replace('rand','uci'))
def stats(ph,arm,ref,y):
    w=(y>1e-12).sum();l=(y< -1e-12).sum()
    loo=(y.sum()-y)/(len(y)-1)
    return [ph,arm,ref,len(y),w,len(y)-w-l,l,y.mean(),*ci(y,y.index),*ci(y,y.index.map(fam)),y.median(),
            loo.min(),loo.max(),y.mean()*128/.03]
def combine(a,ph):
    tree=(a.model!='LR')&(a.kind=='up')
    sf=a[(tree&(a.arm=='Selected'))|(~tree&(a.arm=='Frozen'))].copy()
    assert not sf.duplicated(idx).any()
    sf.arm='SF'
    if ph=='openml':
        a=a.copy()
        a.arm=a.arm.replace({'BetOnly':'SFBet','DrawOnly':'SFDraw','FrozenBet':'SFBet','FrozenDraw':'SFDraw'})
    parts=[a,sf]
    if ph=='random':
        stress=pd.read_csv('stress14.csv.gz').set_index(idx)
        ref=a.query('arm=="UniformCoin"').set_index(idx)
        assert set(stress.index)==set(sf.query('gate!="Keep"').set_index(idx).index)
        ess=ref.copy()
        ess.update(stress)
        ess.arm='ESS'
        gate=ref.copy()
        ix=stress.index[stress.q>=.03]
        gate.update(sf.set_index(idx).loc[ix])
        gate.arm='QThreshold'
        parts.extend([ess.reset_index(),gate.reset_index()])
    b=pd.concat(parts,ignore_index=True)
    b['cohort']=ph
    assert not b.duplicated(idx+['arm']).any() and b.groupby(['task','arm']).size().eq(60).all()
    assert (b.net-b.gain+b['T']*.03/128).abs().max()<1e-11
    return b
def summarize():
    a=pd.concat([combine(compare(),'top'),combine(pd.read_csv('random14.csv.gz'),'random'),
                 combine(pd.read_csv('openml14.csv.gz'),'openml')],ignore_index=True)
    a['paths']=a.panel.map(dict(new=256,legacy=256,extra=256,validation=512,random=256,openml=512))
    keys=['cohort','arm']
    cols=['net','bad','harm','release','T','gain']
    for suffix,more in [('overall',[]),('strata',['kind','model']),('tasks',['task'])]:
        x=a.groupby(keys+more)[cols].mean()
        x['expected_bad_count']=(a.bad*a.paths).groupby([a[k] for k in keys+more]).sum()
        x['harm_given_bad']=x.harm/x.bad.replace(0,np.nan)
        x.to_csv(HERE/(suffix+'.csv'))
    rows=[];loo=[]
    for ph,v in a.groupby('cohort'):
        b=v.pivot_table(index='task',columns='arm',values='net')
        b.to_csv(HERE/(ph+'_net.csv'))
        for arm in b.columns:
            if arm=='UniformCoin':continue
            for ref in ['UniformCoin']+([s for s in ['Frozen','SFBet','SFDraw','Learned'] if s in b] if arm=='SF' else []):
                y=b[arm]-b[ref]
                rows.append(stats(ph,arm,ref,y))
                loo.extend([ph,arm,ref,t,(y.sum()-val)/(len(y)-1)] for t,val in y.items())
        if ph=='openml':
            y=b.SF-b.SFBet-b.SFDraw+b.UniformCoin
            rows.append(stats(ph,'Interaction','zero',y))
    pd.DataFrame(loo,columns=['cohort','arm','ref','excluded','delta']).to_csv(HERE/'loo.csv',index=False)
    p=pd.read_csv('pairs14.csv.gz')
    assert p.groupby(['task','arm']).size().eq(60).all()
    p.groupby(['task','arm'])[['delta','bad_delta','harm_delta','release_delta','residual','excess']].mean().to_csv(HERE/'pairs.csv')
    for arm,v in p.groupby('arm'):
        y=v.groupby('task').delta.mean()
        rows.append(stats('top',arm,'UniformCoin',y))
    t=pd.DataFrame(rows,columns=['cohort','arm','ref','n','win','tie','loss','delta','low','high','cluster_low','cluster_high','median','loo_min','loo_max','label_equivalent'])
    t.to_csv(HERE/'contrasts.csv',index=False)
    print(t.query('arm in ["SF","PairSafe","ESS","QThreshold","Interaction"]').to_string(index=False,float_format=lambda x:'%.7f'%x))
if __name__=='__main__':summarize()

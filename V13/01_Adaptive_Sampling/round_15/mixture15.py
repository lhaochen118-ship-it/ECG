"""Exploratory, exact ex-ante policy mixtures using only the cached cells."""
from analysis15 import *
from results import ci
from final15 import cluster
METRICS=['net','T','bad','harm','release']
def candidate(ph):
    if ph=='freshom':x=pd.read_csv('pairedB.csv.gz')
    else:x=analysis(ph)
    base=x.query('arm=="Carry_IPW"').set_index(idx).sort_index()
    old=x.query('arm=="Hybrid"').set_index(idx).sort_index()
    g=pd.read_csv('gateB15.csv.gz' if ph=='freshom' else 'gate15.csv.gz').set_index(idx).loc[base.index]
    assert old.index.equals(base.index) and g.index.equals(base.index)
    lr=base.index.get_level_values('model')=='LR'
    q=base.q.fillna(0)
    reject=((g.raw<=0)&(q<=.03)&base.q.notna()).astype(float)
    atten=reject*(1-q/.03)
    def blend(p,skip):
        assert p.between(0,1).all() and skip.between(0,1).all()
        return (old[METRICS]+(base[METRICS]-old[METRICS]).mul(p,axis=0)).mul(1-skip,axis=0)
    out=[]
    for tag,p in [('SoftLR',1/(1+lr*(q/.25)**4)),('All',1/(1+(q/.25)**4)),
                  ('LRonly',lr/(1+(q/.25)**4)),('Full',0*q+1),('Ref',0*q)]:
        for rule,skip in [('None',0*q),('Hard',reject),('Ramp',atten)]:
            z=blend(p,skip)
            if rule=='None' and tag in ['Full','Ref']:assert np.allclose(z,(old if tag=='Ref' else base)[METRICS])
            out.append(z.assign(weight=p,skip=skip).groupby('task').mean().assign(arm=tag+'_'+rule,panel=ph).reset_index())
    return pd.concat(out,ignore_index=True)
def summary():
    df=pd.concat([candidate(x) for x in ['hold','openml','freshom']],ignore_index=True)
    df.to_csv(D/'mixture_tasks.csv',index=False)
    ans=[]
    def group(t):
        if t in ['om1049','om1050','om1053','om1067','hold1063']:return 'software'
        if t in ['om41143','om41146','hold41144','hold41145','hold41156','hold41158','hold41164','freshom41142']:return 'automl'
        return cluster(t)
    for name,x in [*list(df.groupby('panel')),('pooled',df)]:
        assert not x.duplicated(['arm','task']).any()
        y=x.pivot(index='task',columns='arm',values='net')
        for tag in y:
            if tag=='Ref_None':continue
            d=y[tag]-y.Ref_None
            t=stats(name,tag,'Hybrid',d)
            t[10:12]=ci(d,d.index.map(group))
            z=x[x.arm==tag]
            ans.append([*t,d.sort_values().iloc[:-2].mean(),*z[METRICS].mean(),(z.net>1e-12).sum()])
    a=pd.DataFrame(ans,columns=[*pd.read_csv(D/'contrasts.csv').columns,*METRICS,'above_zero'])
    a.to_csv(D/'mixture.csv',index=False)
    print(a.query('arm.str.startswith("SoftLR") or cohort=="pooled"',engine='python')[['cohort','arm','n','win','tie','loss','delta','low','high','cluster_low','without_top2','above_zero']].to_string(index=False))
if __name__=='__main__':summary()

"""Reverse transfer to 60 known development datasets. No blind-test claim."""
from retry15 import *
from analysis15 import analysis
from results import fam,ci
from final15 import cluster
PH=['legacy','new','extra','validation']
def learn():
    phases=['openml','hold']+PH
    with ProcessPoolExecutor(6) as pp:
        vals=list(pp.map(feat,[(ph,k) for ph in phases for k in range(len(panel(ph)[0]))],chunksize=8))
    a=pd.DataFrame(vals,columns=['panel',*idx]+['x'+str(i) for i in range(len(vals[0])-5)]).set_index(idx)
    x=pd.concat([analysis('openml'),analysis('hold')])
    train=x.query('arm in ["SF","UniformCoin"] and gate!="Keep"').groupby(idx).net.mean()
    test=a.loc[a.panel.isin(PH)].drop(columns='panel')
    assert len(test)==3600 and not set(train.index.get_level_values('task'))&set(test.index.get_level_values('task'))
    model=ExtraTreesRegressor(n_estimators=256,min_samples_leaf=12,max_features=.7,random_state=1508,n_jobs=6)
    v=train.values
    Y=np.stack([v,v.clip(-.006,.006),v>0],axis=1)
    pred=model.fit(a.loc[train.index].drop(columns='panel'),Y).predict(test)
    pd.DataFrame(pred,index=test.index,columns=['raw','bounded','winprob']).to_csv('gateT15.csv.gz')
def measure():
    old=pd.read_csv('retry.csv.gz')
    mask=(old.kind=='up')&(old.model!='LR')
    ref=pd.concat([old[mask&(old.arm=='Sharp2')|~mask&(old.arm=='Prior')],pd.read_csv('validation.csv.gz').query('arm=="Hybrid"')]).set_index(idx).sort_index()
    base=pd.concat([pd.read_csv(ph+'15.csv.gz') for ph in PH]).set_index(idx).sort_index()
    assert len(base)==3600 and ref.index.equals(base.index) and base.index.is_unique
    assert base.gate.equals(ref.gate) and base.offset.equals(ref.offset) and base.reps.equals(ref.paths)
    g=pd.read_csv('gateT15.csv.gz').set_index(idx).loc[base.index]
    q=base.q.fillna(0)
    p=1/(1+(base.index.get_level_values('model')=='LR')*(q/.25)**4)
    reject=(g.raw<=0)&(q<=.03)&base.q.notna()
    cols=['net','T','release','bad','harm']
    mix=ref[cols]+(base[cols]-ref[cols]).mul(p,axis=0)
    rows=[]
    for name,arm in [('SoftLR_Hard',mix.mul(~reject,axis=0)),('SoftLR_None',mix),('Ref_Hard',ref[cols].mul(~reject,axis=0)),('Ref_None',ref[cols])]:
        z=arm.groupby('task').mean()
        records=z.assign(arm=name,panel=base.groupby('task').panel.first()).reset_index()
        rows.append(records)
    out=pd.concat(rows)
    out.to_csv(D/'transfer_tasks.csv',index=False)
    x=out.pivot(index='task',columns='arm',values='net')
    other=pd.read_csv(D/'mixture_tasks.csv').pivot(index='task',columns='arm',values='net')[x.columns]
    assert not set(x.index)&set(other.index)
    def groups(t):
        if t in ['om1049','om1050','om1053','om1067','hold1063']:return 'software'
        if t in ['om41143','om41146','hold41144','hold41145','hold41156','hold41158','hold41164','freshom41142']:return 'automl'
        return fam(cluster(t))
    lines=[]
    for name,y in [('reverse',x),('all_top',pd.concat([x,other]))]:
        for arm,control in [('SoftLR_Hard','Ref_None'),('SoftLR_Hard','Ref_Hard'),('SoftLR_Hard','SoftLR_None'),('SoftLR_None','Ref_None')]:
            d=y[arm]-y[control]
            t=stats(name,arm,control,d)
            t[10:12]=ci(d,d.index.map(groups))
            lines.append([*t,d.sort_values().iloc[:-2].mean(),(y[arm]>1e-12).sum(),(y[arm]<-1e-12).sum()])
    s=pd.DataFrame(lines,columns=[*pd.read_csv(D/'contrasts.csv').columns,'positive','negative'])
    s.to_csv(D/'transfer.csv',index=False)
    print(s[['cohort','arm','ref','win','tie','loss','delta','low','high','cluster_low','without_top2','positive','negative']].to_string(index=False))
if __name__=='__main__':
    if sys.argv[1]=='gate':learn()
    elif sys.argv[1]=='score':
        for ph in PH:run(ph,['Carry_IPW'],ph+'15.csv.gz')
    else:measure()
